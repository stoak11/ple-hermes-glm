#!/usr/bin/env python3
"""Nous API proxy: reads token from /tmp/nous_token.txt, maps model names."""

import http.server
import urllib.request
import urllib.parse
import json
import time
import os
import sys
import threading

INFERENCE_URL = os.environ.get("NOUS_INFERENCE_URL", "https://inference-api.nousresearch.com")
PROXY_KEY = os.environ.get("MODEL_PROXY_KEY", "ple-proxy-key")
TOKEN_FILE = "/tmp/nous_token.txt"
_token_lock = threading.Lock()
_cached_token = ""
_cached_time = 0

MODEL_MAP = {
    "glm-5.2": "z-ai/glm-5.2",
    "glm-5.2-judge": "z-ai/glm-5.2",
    "claude-opus-5-5": "anthropic/claude-opus-5.5",
    "claude-opus-5-5-judge": "anthropic/claude-opus-5.5",
    "gpt-oss-120b": "openai/gpt-oss-120b",
    "gpt-oss-120b-judge": "openai/gpt-oss-120b",
    "gemini-3.8-flash": "google/gemini-3.8-flash",
    "gemini-3.8-flash-judge": "google/gemini-3.8-flash",
    "gemma-4-26b": "google/gemma-4-26b-a4b-it",
    "gemma-4-26b-judge": "google/gemma-4-26b-a4b-it",
    "llama-4-maverick": "meta-llama/llama-4-maverick",
    "llama-4-maverick-judge": "meta-llama/llama-4-maverick",
    "gemini-4-argon": "google/gemini-4-argon",
    "gemini-4-argon-judge": "google/gemini-4-argon",
    "gemini-4-carbon": "google/gemini-4-carbon",
    "gemini-4-carbon-judge": "google/gemini-4-carbon",
    "gemini-4-neon": "google/gemini-4-neon",
    "gemini-4-neon-judge": "google/gemini-4-neon",
    "gemini-4-hydrogen": "google/gemini-4-hydrogen",
    "gemini-4-hydrogen-judge": "google/gemini-4-hydrogen",
    "gemini-3.1-pro-preview": "google/gemini-3.1-pro-preview",
    "gemini-3.1-pro-preview-judge": "google/gemini-3.1-pro-preview",
}

def get_token():
    global _cached_token, _cached_time
    with _token_lock:
        # Re-read token file every 30 seconds
        if time.time() - _cached_time > 30:
            try:
                with open(TOKEN_FILE, "r") as f:
                    _cached_token = f.read().strip()
                    _cached_time = time.time()
                    print(f"[proxy] Token loaded from file ({len(_cached_token)} chars)", flush=True)
            except:
                pass  # Keep using cached token
        return _cached_token

class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.handle_request("POST")
    def do_GET(self):
        self.handle_request("GET")
    def do_DELETE(self):
        self.handle_request("DELETE")
    def do_PUT(self):
        self.handle_request("PUT")
    
    def handle_request(self, method):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length) if content_length else b""
        
        # Check proxy key
        auth_header = self.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            key = auth_header[7:]
            if key != PROXY_KEY:
                self.send_error(403, "Invalid proxy key")
                return
        
        # Map model name
        if body:
            try:
                data = json.loads(body)
                model = data.get("model", "")
                if model in MODEL_MAP:
                    data["model"] = MODEL_MAP[model]
                    body = json.dumps(data).encode()
            except:
                pass
        
        token = get_token()
        
        # Build forward headers
        fwd_headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": self.headers.get("Content-Type", "application/json"),
        }
        for h in ["Accept", "Mcp-Session-Id", "Mcp-Protocol-Version", "Last-Event-Id"]:
            v = self.headers.get(h)
            if v:
                fwd_headers[h] = v
        
        url = f"{INFERENCE_URL}{self.path}"
        
        for attempt in range(2):
            try:
                req = urllib.request.Request(
                    url,
                    data=body if method == "POST" else None,
                    headers=fwd_headers,
                    method=method
                )
                with urllib.request.urlopen(req, timeout=3600) as resp:
                    self.send_response(resp.status)
                    for k, v in resp.headers.items():
                        if k.lower() not in ("transfer-encoding", "connection", "content-encoding", "content-length"):
                            self.send_header(k, v)
                    # Force content-length for non-streaming, or just stream
                    self.end_headers()
                    while True:
                        chunk = resp.read(8192)
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        self.wfile.flush()
                    return
            except urllib.error.HTTPError as e:
                if e.code == 401 and attempt == 0:
                    # Force token re-read
                    global _cached_time
                    with _token_lock:
                        _cached_time = 0
                    token = get_token()
                    fwd_headers["Authorization"] = f"Bearer {token}"
                    print("[proxy] 401, re-reading token...", flush=True)
                    continue
                resp_body = e.read()
                self.send_response(e.code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(resp_body)))
                self.end_headers()
                self.wfile.write(resp_body)
                print(f"[proxy] Error {e.code} for {self.path[:50]}", flush=True)
                return
            except Exception as e:
                error = json.dumps({"error": {"message": str(e)}}).encode()
                self.send_response(502)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(error)))
                self.end_headers()
                self.wfile.write(error)
                print(f"[proxy] Exception: {e}", flush=True)
                return
    
    def log_message(self, format, *args):
        pass  # Quiet

if __name__ == "__main__":
    print(f"[proxy] Starting on port 4000", flush=True)
    print(f"[proxy] Token file: {TOKEN_FILE}", flush=True)
    print(f"[proxy] Inference URL: {INFERENCE_URL}", flush=True)
    
    # Write initial token if env var is set
    initial_token = os.environ.get("NOUS_ACCESS_TOKEN", "")
    if initial_token:
        with open(TOKEN_FILE, "w") as f:
            f.write(initial_token)
        print(f"[proxy] Initial token written ({len(initial_token)} chars)", flush=True)
    
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 4000), ProxyHandler)
    server.serve_forever()
