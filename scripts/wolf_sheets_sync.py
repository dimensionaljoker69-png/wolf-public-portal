from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any


def _sha256_file(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _last_jsonl_entry(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return {}
    try:
        parsed = json.loads(lines[-1])
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        return {"parse_error": True}


def build_sheets_bundle(
    repo_root: Path,
    packet_path: Path,
    telemetry_path: Path,
    ledger_path: Path,
    sheet_id: str,
) -> dict[str, Any]:
    now_ms = int(time.time() * 1000)
    packet = json.loads(packet_path.read_text(encoding="utf-8")) if packet_path.exists() else {}
    telemetry = json.loads(telemetry_path.read_text(encoding="utf-8")) if telemetry_path.exists() else {}
    ledger_tail = _last_jsonl_entry(ledger_path)

    status = str(packet.get("commercial_status", "HOLD_FOR_STABILITY"))
    telemetry_ok = bool(packet.get("telemetry_ok", False))
    allow_uplink = status == "READY_FOR_DISPATCH" and telemetry_ok

    spine_sha12 = str(packet.get("spine_add_sha12", "MISSING"))
    telemetry_sha = _sha256_file(telemetry_path)
    ledger_digest = str(ledger_tail.get("receipt_hash") or ledger_tail.get("gate_sha256") or ledger_tail.get("digest_sha256") or ledger_tail.get("hash") or "MISSING")

    tabs: dict[str, list[dict[str, Any]]] = {
        "SPINE_RECEIPTS": [
            {
                "ts_epoch_ms": now_ms,
                "spine_add_sha12": spine_sha12,
                "ledger_digest": ledger_digest,
                "ledger_path": str(ledger_path),
            }
        ],
        "TELEMETRY_GATE": [
            {
                "ts_epoch_ms": now_ms,
                "spine_add_sha12": spine_sha12,
                "mode": str(packet.get("telemetry_mode", telemetry.get("mode", "UNKNOWN"))),
                "telemetry_ok": telemetry_ok,
                "telemetry_sha256": telemetry_sha,
            }
        ],
        "BUSINESS_PACKETS": [
            {
                "ts_epoch_ms": now_ms,
                "spine_add_sha12": spine_sha12,
                "commercial_status": status,
                "uplink_allowed": allow_uplink,
            }
        ],
        "NOTES_AND_FIX_WALL": [
            {
                "ts_epoch_ms": now_ms,
                "spine_add_sha12": spine_sha12,
                "severity": "HIGH" if not allow_uplink else "INFO",
                "component": "wolf_business_packet.py",
                "finding": "Telemetry missing/degraded; uplink held fail-closed." if not allow_uplink else "Gate clear.",
                "suggested_fix": "Populate explicit non-degraded telemetry mode before enabling Sheets POST.",
                "status": "OPEN" if not allow_uplink else "CLEAR",
            }
        ],
    }

    raw_tabs = json.dumps(tabs, sort_keys=True, separators=(",", ":")).encode("utf-8")
    bundle_digest = hashlib.sha256(raw_tabs).hexdigest()

    return {
        "sheet_id": sheet_id,
        "dry_run": True,
        "uplink_allowed": allow_uplink,
        "bundle_digest_sha256": bundle_digest,
        "tabs": tabs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build dry-run interconnected W.O.L.F. Sheets bundle.")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--packet", type=Path, default=Path(".wolf_business_packet.json"))
    parser.add_argument("--telemetry", type=Path, default=Path("apps/sky_sentinel/telemetry.json"))
    parser.add_argument("--ledger", type=Path, default=Path.home() / ".wolf_gate_ledger.jsonl")
    parser.add_argument("--sheet-id", default="1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI")
    parser.add_argument("--out", type=Path, default=Path(".wolf_sheets_bundle.json"))
    args = parser.parse_args()

    bundle = build_sheets_bundle(args.repo, args.packet, args.telemetry, args.ledger, args.sheet_id)
    args.out.write_text(json.dumps(bundle, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(args.out), "uplink_allowed": bundle["uplink_allowed"], "digest": bundle["bundle_digest_sha256"][:16]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
