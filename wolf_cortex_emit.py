# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
from __future__ import annotations

import hashlib
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CONTROLLER_NAME = "NODE_RIGHT_AND_LEFT"
DEFAULT_APP_ID = "WOLF_HUMAN_BYPASS"
DEFAULT_URL_FILE = Path.home() / ".wolf_cortex_url"


def resolve_cortex_url(override_url: str = "") -> str:
    if override_url.strip():
        return override_url.strip()
    env_url = os.environ.get("WOLF_CORTEX_URL", "").strip()
    if env_url:
        return env_url
    if DEFAULT_URL_FILE.exists():
        return DEFAULT_URL_FILE.read_text(encoding="utf-8").strip()
    return ""


def emit_event(event: dict, app_id: str = DEFAULT_APP_ID, url: str = "") -> dict:
    target_url = resolve_cortex_url(url)
    payload = {
        "app_id": app_id,
        "controller": CONTROLLER_NAME,
        "canonical_gate": "Z01-FIRE-ARIES",
        "emitted_utc": datetime.now(timezone.utc).isoformat(),
        "event": event,
    }
    raw = json.dumps(payload, sort_keys=True).encode("utf-8")
    payload["sha256"] = hashlib.sha256(raw).hexdigest()

    if not target_url:
        return {"status": "QUEUED_LOCAL_ONLY", "controller": CONTROLLER_NAME, "sha256": payload["sha256"]}

    req = urllib.request.Request(
        target_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return {"status": "DISPATCHED", "http_code": resp.status, "response": body}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"status": "DEFERRED_OFFLINE", "error": str(exc), "sha256": payload["sha256"]}
