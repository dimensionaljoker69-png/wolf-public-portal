#!/usr/bin/env python3
"""W.O.L.F. feedback puller with strict list-shape and manifest guards."""
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎

from datetime import datetime, timezone
import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_FILE = os.environ.get("WOLF_FEEDBACK_OUT", os.path.join(REPO_DIR, "feedback_queue.jsonl"))
QUARANTINE_FILE = os.environ.get(
    "WOLF_FEEDBACK_QUARANTINE",
    os.path.join(REPO_DIR, "feedback_manifest_quarantine.jsonl"),
)
CANDIDATE_LIST_KEYS = ("feedback", "items", "rows", "entries", "records", "data")
CANDIDATE_ROUTES = (
    None,
    {"action": "feedback"},
    {"mode": "feedback"},
    {"route": "feedback"},
    {"feed": "feedback"},
)


def _fetch_json(base_url: str, params: dict | None = None):
    url = base_url
    if params:
        sep = "&" if "?" in base_url else "?"
        url = f"{base_url}{sep}{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
    return url, json.loads(raw)


def _extract_rows(payload):
    if isinstance(payload, list):
        return [r for r in payload if isinstance(r, dict)], "root_list"
    if isinstance(payload, dict):
        for key in CANDIDATE_LIST_KEYS:
            val = payload.get(key)
            if isinstance(val, list) and all(isinstance(r, dict) for r in val):
                return val, f"dict.{key}"
    return None, None


def _append_jsonl(path: str, obj: dict) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, sort_keys=True) + "\n")


def pull_feedback() -> int:
    base_url = os.environ.get("WOLF_SHEET_SYNC_URL", "").strip()
    if not base_url:
        print("ERROR: WOLF_SHEET_SYNC_URL is not set", file=sys.stderr)
        return 2

    rows = None
    source_mode = None
    last_url = base_url
    last_payload = None

    for params in CANDIDATE_ROUTES:
        try:
            url, payload = _fetch_json(base_url, params)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            print(f"WARN: fetch failed for {params}: {exc}", file=sys.stderr)
            continue
        last_url = url
        last_payload = payload
        extracted, mode = _extract_rows(payload)
        if extracted is not None:
            rows = extracted
            source_mode = f"{mode} ({url})"
            break

    now_iso = datetime.now(timezone.utc).isoformat()
    if rows is None:
        _append_jsonl(
            QUARANTINE_FILE,
            {
                "quarantined_at": now_iso,
                "url": last_url,
                "reason": "non_feedback_manifest_or_dict_keys",
                "keys": sorted(last_payload.keys()) if isinstance(last_payload, dict) else type(last_payload).__name__,
                "payload": last_payload,
            },
        )
        print(
            f"BLOCKED: endpoint returned non-feedback payload; quarantined to {QUARANTINE_FILE}",
            file=sys.stderr,
        )
        return 3

    seen = set()
    if os.path.exists(OUT_FILE):
        with open(OUT_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                    if "fp" in rec:
                        seen.add(rec["fp"])
                except json.JSONDecodeError:
                    continue

    added = 0
    for row in rows:
        canonical = json.dumps(row, sort_keys=True, separators=(",", ":"))
        fp = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]
        if fp in seen:
            continue
        seen.add(fp)
        _append_jsonl(
            OUT_FILE,
            {
                "fp": fp,
                "ingested_at": now_iso,
                "source": source_mode,
                "status": "new",
                "data": row,
            },
        )
        added += 1

    print(f"OK: ingested {added} new feedback rows from {source_mode} -> {OUT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(pull_feedback())
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
