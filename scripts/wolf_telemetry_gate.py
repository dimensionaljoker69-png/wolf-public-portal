#!/usr/bin/env python3
"""Read-only telemetry check feeding a single load score into wolf_hysteresis_gate.py."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"
REQUIRED_KEYS = ("schema", "generated_utc", "site", "targets", "schedule")


def main() -> int:
    parser = argparse.ArgumentParser(description="Gate telemetry.json through hysteresis.")
    parser.add_argument("--telemetry", default="apps/sky_sentinel/telemetry.json")
    parser.add_argument("--state-file", default=str(Path.home() / ".wolf_hysteresis_state.json"))
    parser.add_argument("--depth", type=int, default=1)
    parser.add_argument("--writes", type=int, default=0)
    args = parser.parse_args()

    path = Path(args.telemetry).expanduser()
    if not path.is_file():
        print(f"FAIL missing_telemetry path={path} sig={SIGNATURE}")
        return 2

    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        print(f"FAIL telemetry_not_object sig={SIGNATURE}")
        return 2

    missing = [k for k in REQUIRED_KEYS if k not in data]
    if missing:
        print(f"FAIL missing_keys={','.join(missing)} sig={SIGNATURE}")
        return 2

    targets = data.get("targets")
    target_count = len(targets) if isinstance(targets, (list, dict)) else 0
    size_kb = path.stat().st_size / 1024.0
    load_score = min(0.95, round(0.05 + 0.45 * (target_count / 400.0) + 0.45 * (size_kb / 2048.0), 4))

    proc = subprocess.run(
        [
            sys.executable,
            "scripts/wolf_hysteresis_gate.py",
            "--state-file",
            args.state_file,
            "--load",
            str(load_score),
            "--depth",
            str(args.depth),
            "--writes",
            str(args.writes),
        ],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
    )
    out = (proc.stdout or proc.stderr).strip()
    print(f"TARGETS={target_count} SIZE_KB={size_kb:.1f} LOAD={load_score} -> {out}")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
