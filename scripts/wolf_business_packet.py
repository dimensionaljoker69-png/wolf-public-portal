from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def build_business_packet(repo_root: Path, telemetry_path: Path, out_path: Path) -> dict[str, object]:
    telemetry_ok = False
    mode = "UNKNOWN"
    allow_writes = False

    if telemetry_path.exists():
        try:
            telemetry = json.loads(telemetry_path.read_text(encoding="utf-8"))
            if isinstance(telemetry, dict):
                raw_mode = str(telemetry.get("mode", "")).strip().upper()
                if raw_mode:
                    mode = raw_mode
                    telemetry_ok = True
                allow_writes = (telemetry.get("allow_writes") is True) if "allow_writes" in telemetry else (mode == "NOMINAL" and int(telemetry.get("writes_in_window", 0)) < 60)
        except json.JSONDecodeError:
            mode = "INVALID_JSON"

    uplink_eligible = (
        telemetry_ok
        and allow_writes
        and mode not in {"UNKNOWN", "INVALID_JSON"}
        and not mode.startswith(("DEGRADED", "TRIPPED"))
    )

    add_path = repo_root / ".wolf_spine_add.md"
    add_text = add_path.read_text(encoding="utf-8").strip() if add_path.exists() else "MISSING"
    add_sha = hashlib.sha256(add_text.encode("utf-8")).hexdigest()[:12]

    packet: dict[str, object] = {
        "commercial_status": "READY_FOR_DISPATCH" if uplink_eligible else "HOLD_FOR_STABILITY",
        "telemetry_ok": telemetry_ok,
        "telemetry_mode": mode,
        "spine_add_sha12": add_sha,
        "lanes": {
            "field_trades": "Steel Daddies (arbor, rigging, carpentry, closeout receipts)",
            "industrial_audit": "Site/curb/safety verification (gated telemetry)",
            "public_portal": "W.O.L.F. visitor-safe portal & media",
        },
        "external_rule": "No raw drift, quarantine manifests, or internal host/secret paths in client packets.",
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(packet, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out_path)
    return packet


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate gated W.O.L.F. business handoff packet.")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--telemetry", type=Path, default=Path.home() / ".wolf_hysteresis_state.json")
    parser.add_argument("--out", type=Path, default=Path(".wolf_business_packet.json"))
    args = parser.parse_args()

    packet = build_business_packet(args.repo, args.telemetry, args.out)
    print(json.dumps(packet, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
