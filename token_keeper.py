#!/usr/bin/env python3
"""Keep /tmp/nous_token.txt holding a live Nous inference token.

The Nous OAuth access token (the "invoke JWT" the gateway calls `agent_key`)
lives one hour. Long local runs — the PLE dev-set eval can run for hours —
outlive it, so this keeper refreshes the grant from the Hermes auth store
before expiry and writes both the store and the token file the proxy reads.

Rotation matters: the Portal issues a NEW refresh token on every refresh, so
the keeper writes the new pair back into auth.json (under the lock Hermes
uses) and refreshes early, so the gateway rarely has to refresh itself.

Run: nohup python3 token_keeper.py > /tmp/token_keeper.log 2>&1 &
"""

import datetime
import fcntl
import json
import os
import tempfile
import time
import urllib.parse
import urllib.request

AUTH = "/home/debian/.hermes/auth.json"
LOCK = "/home/debian/.hermes/auth.lock"
TOKEN_FILE = "/tmp/nous_token.txt"
EARLY_S = 300      # refresh when less than 5 min of life left
SLEEP_S = 60


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def parse(ts):
    try:
        return datetime.datetime.fromisoformat(str(ts))
    except (TypeError, ValueError):
        return None


def refresh(refresh_token, portal, client_id):
    body = urllib.parse.urlencode(
        {"grant_type": "refresh_token", "client_id": client_id}).encode()
    req = urllib.request.Request(
        f"{portal.rstrip('/')}/api/oauth/token", data=body,
        headers={"x-nous-refresh-token": refresh_token,
                 "Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def persist(payload):
    """Write the rotated grant into auth.json and the proxy token file."""
    handle = open(AUTH.replace("auth.json", "auth.lock"), "w")
    fcntl.flock(handle, fcntl.LOCK_EX)
    try:
        with open(AUTH) as fh:
            store = json.load(fh)
        stamp = now()
        ttl = int(payload.get("expires_in") or 3600)
        expires_at = (stamp + datetime.timedelta(seconds=ttl)).isoformat()
        access = payload["access_token"]
        fields = {
            "access_token": access,
            "refresh_token": payload.get("refresh_token"),
            "obtained_at": stamp.isoformat(),
            "expires_at": expires_at,
            "expires_in": ttl,
            "agent_key": access,
            "agent_key_expires_at": expires_at,
            "agent_key_obtained_at": stamp.isoformat(),
            "agent_key_reused": False,
        }
        if payload.get("scope"):
            fields["scope"] = payload["scope"]
        if payload.get("inference_base_url"):
            fields["inference_base_url"] = payload["inference_base_url"]
        state = store.setdefault("providers", {}).get("nous")
        if isinstance(state, dict):
            state.update(fields)
        for entry in store.get("credential_pool", {}).get("nous", []):
            entry.update(fields)
            entry["last_status"] = "ok"
            for key in ("failure_reason", "cooldown_kind", "last_error_message",
                        "last_error_code"):
                entry.pop(key, None)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(AUTH))
        with os.fdopen(fd, "w") as fh:
            json.dump(store, fh, indent=2)
        os.chmod(tmp, 0o600)
        os.replace(tmp, AUTH)
        with open(TOKEN_FILE, "w") as fh:
            fh.write(access)
        return expires_at
    finally:
        fcntl.flock(handle, fcntl.LOCK_UN)
        handle.close()


def main():
    print("[keeper] started", flush=True)
    while True:
        try:
            with open(AUTH) as fh:
                nous = json.load(fh)["providers"]["nous"]
            access = nous.get("agent_key") or nous.get("access_token") or ""
            try:
                disk = open(TOKEN_FILE).read().strip()
            except OSError:
                disk = ""
            if access and disk != access:
                with open(TOKEN_FILE, "w") as fh:
                    fh.write(access)
                print(f"[keeper] synced store token ({len(access)} chars)", flush=True)
            expires = parse(nous.get("agent_key_expires_at") or nous.get("expires_at"))
            if expires is None or expires.timestamp() - now().timestamp() < EARLY_S:
                rotated = refresh(nous["refresh_token"],
                                  nous.get("portal_base_url", "https://portal.nousresearch.com"),
                                  nous.get("client_id", "hermes-cli"))
                print(f"[keeper] refreshed grant -> {persist(rotated)}", flush=True)
        except Exception as exc:
            print(f"[keeper] {type(exc).__name__}: {exc}", flush=True)
        time.sleep(SLEEP_S)


if __name__ == "__main__":
    main()
