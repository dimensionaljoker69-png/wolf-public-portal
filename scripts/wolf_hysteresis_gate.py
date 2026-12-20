#!/usr/bin/env python3
"""Dual-watermark hysteresis and blast-radius gate for W.O.L.F. telemetry and loops."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"
DEFAULT_STATE_FILE = Path.home() / ".wolf_hysteresis_state.json"


def load_state(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {"mode": "NOMINAL", "depth": 0, "writes_in_window": 0, "window_start": 0.0}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return {"mode": "NOMINAL", "depth": 0, "writes_in_window": 0, "window_start": 0.0}
    return raw


def save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def evaluate_hysteresis(
    state: dict[str, Any],
    load_score: float,
    depth: int,
    writes: int,
    now_s: float,
    enter_degraded: float = 0.75,
    exit_degraded: float = 0.45,
    max_depth: int = 2,
    max_writes_per_min: int = 60,
) -> tuple[str, str, dict[str, Any]]:
    mode = str(state.get("mode", "NOMINAL"))
    window_start = float(state.get("window_start", 0.0))
    window_writes = int(state.get("writes_in_window", 0))

    if now_s - window_start >= 60.0:
        window_start = now_s
        window_writes = 0

    if depth > max_depth:
        next_state = {
            "mode": "TRIPPED_DEPTH",
            "depth": depth,
            "writes_in_window": window_writes,
            "window_start": window_start,
            "updated_unix": now_s,
        }
        return "TRIP", "MAX_DEPTH_EXCEEDED", next_state

    projected_writes = window_writes + max(writes, 0)
    if projected_writes > max_writes_per_min:
        next_state = {
            "mode": "TRIPPED_QUOTA",
            "depth": depth,
            "writes_in_window": window_writes,
            "window_start": window_start,
            "updated_unix": now_s,
        }
        return "TRIP", "BLAST_RADIUS_QUOTA", next_state

    if mode == "NOMINAL" and load_score >= enter_degraded:
        mode = "DEGRADED"
        reason = "ENTER_DEGRADED"
    elif mode == "DEGRADED" and load_score <= exit_degraded:
        mode = "NOMINAL"
        reason = "EXIT_DEGRADED"
    elif mode.startswith("TRIPPED") and load_score <= exit_degraded and depth <= max_depth:
        mode = "DEGRADED"
        reason = "RECOVER_TO_DEGRADED"
    else:
        reason = f"HOLD_{mode}"

    next_state = {
        "mode": mode,
        "depth": depth,
        "writes_in_window": projected_writes,
        "window_start": window_start,
        "updated_unix": now_s,
    }
    return "ALLOW", reason, next_state


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate hysteresis and blast-radius caps.")
    parser.add_argument("--state-file", default=str(DEFAULT_STATE_FILE), help="State JSON path.")
    parser.add_argument("--load", type=float, default=0.25, help="Normalized load score (0.0-1.0).")
    parser.add_argument("--depth", type=int, default=1, help="Current loop/generation depth.")
    parser.add_argument("--writes", type=int, default=1, help="Writes requested in this pass.")
    parser.add_argument("--max-depth", type=int, default=2, help="Hard max recursion/depth cap.")
    parser.add_argument("--max-writes", type=int, default=60, help="Max writes per 60s window.")
    args = parser.parse_args()

    now_s = time.time()
    path = Path(args.state_file).expanduser()
    state = load_state(path)
    action, reason, next_state = evaluate_hysteresis(
        state=state,
        load_score=args.load,
        depth=args.depth,
        writes=args.writes,
        now_s=now_s,
        max_depth=args.max_depth,
        max_writes_per_min=args.max_writes,
    )
    save_state(path, next_state)
    print(
        f"{action} mode={next_state['mode']} reason={reason} "
        f"writes={next_state['writes_in_window']}/{args.max_writes} sig={SIGNATURE}"
    )
    return 0 if action == "ALLOW" else 2


if __name__ == "__main__":
    raise SystemExit(main())
