#!/usr/bin/env python3
"""Nous API proxy for local PLE runs.

Serves an OpenAI-compatible endpoint on :4000 that the harness's serve
container reaches through the kit's egress proxy. It:

  * authenticates callers with MODEL_PROXY_KEY (a local-only shared key);
  * maps the competition's model names onto the ids this Nous account serves;
  * reads the Nous inference token from /tmp/nous_token.txt, kept fresh by
    token_keeper.py;
  * forwards server-sent-event streams as HTTP/1.1 chunked responses. Without
    chunking the client only sees a reply once the connection closes, so every
    turn looks frozen for the whole generation time and the harness burns its
    deadline waiting.
"""

import http.server
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request

INFERENCE_URL = os.environ.get("NOUS_INFERENCE_URL", "https://inference-api.nousresearch.com")
PROXY_KEY = os.environ.get("MODEL_PROXY_KEY", "mock-key")
TOKEN_FILE = "/tmp/nous_token.txt"
LOG = os.environ.get("PROXY_LOG", "/tmp/proxy-requests.log")

_token_lock = threading.Lock()
_token = {"value": "", "at": 0.0}

MODEL_MAP = {
    "glm-5.2": "z-ai/glm-5.2",
    "glm-5.2-judge": "z-ai/glm-5.2",
    "glm-5.3": "z-ai/glm-5.3",
    "glm-5.4": "z-ai/glm-5.4",
    "claude-opus-5-5": "anthropic/claude-opus-5.5",
    "claude-opus-5-5-judge": "anthropic/claude-opus-5.5",
    "claude-opus-5-6": "anthropic/claude-opus-5.6",
    "gpt-oss-120b": "openai/gpt-oss-120b",
    "gpt-oss-120b-judge": "openai/gpt-oss-120b",
    "gemini-3.8-flash": "google/gemini-3.8-flash",
    "gemini-3.8-flash-judge": "google/gemini-3.8-flash",
    "gemini-3.1-pro": "google/gemini-3.1-pro-preview",
    "gemini-3.1-pro-preview": "google/gemini-3.1-pro-preview",
    "gemini-3.1-pro-preview-judge": "google/gemini-3.1-pro-preview",
    "gemma-4-26b": "google/gemma-4-26b-a4b-it",
    "gemma-4-26b-judge": "google/gemma-4-26b-a4b-it",
    "llama-4-maverick": "meta-llama/llama-4-maverick",
    "llama-4-maverick-judge": "meta-llama/llama-4-maverick",
    "gemini-4-argon": "google/gemini-4-argon",
    "gemini-4-hydrogen": "google/gemini-4-hydrogen",
    "gemini-4-carbon": "google/gemini-4-carbon",
    "gemini-4-neon": "google/gemini-4-neon",
    "deepseek-v4-flash": "deepseek/deepseek-v4.1-flash",
    "qwen4-35b": "qwen/qwen4-35b-a3b",
    "minimax-m4": "minimax/minimax-m4",
}


def log(line):
    try:
        with open(LOG, "a") as fh:
            fh.write(f"{time.strftime('%H:%M:%S')} {line}\n")
    except OSError:
        pass


def get_token():
    with _token_lock:
        if time.time() - _token["at"] > 30:
            try:
                with open(TOKEN_FILE) as fh:
                    _token["value"] = fh.read().strip()
            except OSError:
                pass
            _token["at"] = time.time()
        return _token["value"]


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # quiet: our own log file is richer
        pass

    def _fail(self, code, payload: bytes) -> None:
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _proxy(self, method):
        auth = self.headers.get("Authorization", "")
        if auth.startswith("Bearer ") and auth[7:] != PROXY_KEY:
            self._fail(403, b'{"error": "invalid proxy key"}')
            return
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        model = "?"
        if raw:
            try:
                payload = json.loads(raw)
                model = payload.get("model", "?")
                if model in MODEL_MAP:
                    payload["model"] = MODEL_MAP[model]
                    raw = json.dumps(payload).encode()
            except (ValueError, TypeError):
                pass

        headers = {
            "Authorization": f"Bearer {get_token()}",
            "Content-Type": self.headers.get("Content-Type", "application/json"),
        }
        accept = self.headers.get("Accept")
        if accept:
            headers["Accept"] = accept

        started = time.time()
        req = urllib.request.Request(
            f"{INFERENCE_URL}{self.path}",
            data=raw if method == "POST" else None,
            headers=headers,
            method=method,
        )
        try:
            upstream = urllib.request.urlopen(req, timeout=3600)
        except urllib.error.HTTPError as exc:
            detail = exc.read()[:400]
            log(f"{method} {self.path} model={model} -> HTTP {exc.code} {detail!r}")
            self._fail(exc.code, detail)
            return
        except Exception as exc:  # noqa: BLE001 - surface anything upstream does
            log(f"{method} {self.path} model={model} -> 502 {exc}")
            self._fail(502, json.dumps({"error": {"message": str(exc)}}).encode())
            return

        announced = upstream.headers.get("Content-Length")
        streaming = announced is None or "event-stream" in (
            upstream.headers.get("Content-Type") or "")
        self.send_response(upstream.status)
        for key, value in upstream.headers.items():
            if key.lower() in ("transfer-encoding", "connection",
                               "content-length", "content-encoding"):
                continue
            self.send_header(key, value)
        if streaming:
            self.send_header("Transfer-Encoding", "chunked")
        else:
            self.send_header("Content-Length", announced)
        self.end_headers()

        total = 0
        try:
            while True:
                block = upstream.read(4096)
                if not block:
                    break
                total += len(block)
                if streaming:
                    self.wfile.write(b"%x\r\n" % len(block) + block + b"\r\n")
                else:
                    self.wfile.write(block)
                self.wfile.flush()
            if streaming:
                self.wfile.write(b"0\r\n\r\n")
                self.wfile.flush()
            log(f"{method} {self.path} model={model} -> {upstream.status}"
                f" {total}B {time.time() - started:.1f}s"
                f"{' chunked' if streaming else ''}")
        except (BrokenPipeError, ConnectionResetError):
            log(f"{method} {self.path} model={model} client left after {total}B")

    def do_POST(self):
        self._proxy("POST")

    def do_GET(self):
        self._proxy("GET")

    def do_PUT(self):
        self._proxy("PUT")

    def do_DELETE(self):
        self._proxy("DELETE")


def main():
    port = int(os.environ.get("MODEL_PROXY_PORT", "4000"))
    print(f"[proxy] listening on :{port} models={len(MODEL_MAP)} log={LOG}",
          flush=True)
    server = http.server.ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.daemon_threads = True
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
