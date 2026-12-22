from __future__ import annotations
import argparse, hashlib, json, subprocess, time
from pathlib import Path

def load_json(path: Path) -> dict:
    if not path.exists(): return {"_missing": True}
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {"_non_dict": True}
    except Exception as e:
        return {"_error": str(e)}

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path(".wolf_system_rollup.json"))
    args = ap.parse_args()
    try:
        head_sha = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
        branch = subprocess.check_output(["git", "branch", "--show-current"], text=True).strip()
    except Exception:
        head_sha, branch = "UNKNOWN", "UNKNOWN"
    sources = {
        "packet": load_json(Path(".wolf_business_packet.json")),
        "sheets": load_json(Path(".wolf_sheets_bundle.json")),
        "swarm": load_json(Path(".wolf_swarm_plan.json")),
        "mycelium": load_json(Path(".wolf_mycelium_state.json")),
    }
    rollup = {
        "ts_epoch_ms": int(time.time() * 1000),
        "branch": branch,
        "head_sha": head_sha,
        "uplink_allowed": bool(sources["sheets"].get("uplink_allowed", False)),
        "quorum_state": sources["swarm"].get("quorum_state", "UNKNOWN"),
        "root_uplink_weight": ((sources["mycelium"].get("channels") or {}).get("root_uplink") or {}).get("weight"),
        "sources": sources,
    }
    digest = hashlib.sha256(json.dumps(rollup, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    rollup["rollup_sha256"] = digest
    args.out.write_text(json.dumps(rollup, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(args.out), "branch": branch, "head_sha": head_sha, "uplink_allowed": rollup["uplink_allowed"], "digest": digest[:16]}))
    return 0

if __name__ == "__main__": raise SystemExit(main())
