from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path

def verify_envelope(data: dict) -> tuple[bool, str]:
    if data.get("schema") != "wolf.guest.envelope.v1":
        return False, "BAD_SCHEMA"
    if data.get("trust_zone") != "EXTERNAL_UNTRUSTED":
        return False, "UNSANDBOXED_ZONE"
    if data.get("role") not in {"scout", "submitter"}:
        return False, "DISALLOWED_ROLE"
    claimed = str(data.get("envelope_sha256", ""))
    body = {k: v for k, v in data.items() if k != "envelope_sha256"}
    calc = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    if not claimed or claimed != calc:
        return False, "DIGEST_MISMATCH"
    role = data.get("role")
    if role == "scout" and data.get("note"):
        return False, "SCOUT_NOTE_FORBIDDEN"
    if role == "submitter" and data.get("telemetry_probe"):
        return False, "SUBMITTER_PROBE_FORBIDDEN"
    return True, "QUARANTINE_STAGE_OK"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", type=Path, required=True)
    args = ap.parse_args()
    data = json.loads(args.src.read_text(encoding="utf-8"))
    ok, reason = verify_envelope(data if isinstance(data, dict) else {})
    print(json.dumps({"ok": ok, "reason": reason, "guest_id": (data or {}).get("guest_id", "UNKNOWN")}))
    return 0 if ok else 2

if __name__ == "__main__": raise SystemExit(main())
