from __future__ import annotations
import argparse, json, time
from pathlib import Path

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--telemetry", type=Path, default=Path.home() / ".wolf_hysteresis_state.json")
    ap.add_argument("--out", type=Path, default=Path(".wolf_swarm_plan.json"))
    args = ap.parse_args()
    mode = "UNKNOWN"
    if args.telemetry.exists():
        try:
            d = json.loads(args.telemetry.read_text(encoding="utf-8"))
            if isinstance(d, dict): mode = str(d.get("mode", "UNKNOWN")).strip().upper() or "UNKNOWN"
        except Exception: mode = "INVALID_JSON"
    degraded = mode.startswith(("DEGRADED", "TRIPPED")) or mode in {"UNKNOWN", "INVALID_JSON"}
    plan = {"ts_epoch_ms": int(time.time()*1000), "telemetry_mode": mode, "quorum_state": "LOCAL_STIGMERGY_ONLY" if degraded else "QUORUM_READY", "active_nodes": [{"node_id": "citadel-tab", "role": "archivist"}, {"node_id": "anti-node-106", "role": "cold_vault"}], "shed_nodes": [{"node_id": "node-alpha-92", "reason": f"BACKPRESSURE_{mode}" if degraded else "NONE"}]}
    args.out.write_text(json.dumps(plan, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"out": str(args.out), "quorum_state": plan["quorum_state"], "mode": mode}))
    return 0

if __name__ == "__main__": raise SystemExit(main())
