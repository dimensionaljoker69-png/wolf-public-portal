from __future__ import annotations
import argparse, json, math, time
from pathlib import Path

def decay_weight(age_s: float, half_life_s: float = 900.0, penalized: bool = False) -> float:
    base = math.pow(0.5, max(0.0, age_s) / max(1.0, half_life_s))
    return round(base * (0.25 if penalized else 1.0), 4)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--telemetry", type=Path, default=Path.home() / ".wolf_hysteresis_state.json")
    ap.add_argument("--out", type=Path, default=Path(".wolf_mycelium_state.json"))
    args = ap.parse_args()
    mode = "UNKNOWN"
    if args.telemetry.exists():
        try:
            d = json.loads(args.telemetry.read_text(encoding="utf-8"))
            if isinstance(d, dict): mode = str(d.get("mode", "UNKNOWN")).strip().upper() or "UNKNOWN"
        except Exception: mode = "INVALID_JSON"
    penalized = mode.startswith(("DEGRADED", "TRIPPED")) or mode in {"UNKNOWN", "INVALID_JSON"}
    state = {
        "ts_epoch_ms": int(time.time() * 1000),
        "mode": mode,
        "channels": {
            "canopy_spine": {"weight": decay_weight(30, 900, penalized), "role": "receipt_anchor"},
            "moss_buffer": {"weight": decay_weight(120, 1800, False), "role": "local_cache_ttl"},
            "root_uplink": {"weight": decay_weight(30, 600, penalized), "role": "sheets_gate"},
        },
    }
    args.out.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(args.out), "penalized": penalized, "root_uplink": state["channels"]["root_uplink"]["weight"]}))
    return 0

if __name__ == "__main__": raise SystemExit(main())
