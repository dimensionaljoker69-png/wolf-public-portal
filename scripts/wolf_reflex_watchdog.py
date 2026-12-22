#!/usr/bin/env python3
"""Fail-closed reflex watchdog validator for edge/MCU actuation frames."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"


def evaluate_reflex(
    frame: dict[str, object],
    now_s: float,
    max_age_s: float = 0.75,
    max_effort: float = 0.85,
) -> tuple[bool, str]:
    if bool(frame.get("estop_latched", False)):
        return False, "ESTOP_LATCHED"

    try:
        cmd_unix = float(frame["cmd_unix"])
        effort = abs(float(frame["effort"]))
    except (KeyError, TypeError, ValueError):
        return False, "MALFORMED_FRAME"

    age_s = now_s - cmd_unix
    if age_s < 0 or age_s > max_age_s:
        return False, "STALE_HEARTBEAT"

    if effort > max_effort:
        return False, "EFFORT_CLAMP_EXCEEDED"

    return True, "REFLEX_ALLOW"


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an actuation reflex frame.")
    parser.add_argument("--frame", required=True, help="Path to JSON reflex frame.")
    parser.add_argument("--max-age", type=float, default=0.75, help="Max heartbeat age (s).")
    parser.add_argument("--max-effort", type=float, default=0.85, help="Max normalized effort.")
    args = parser.parse_args()

    frame = json.loads(Path(args.frame).expanduser().read_text(encoding="utf-8"))
    ok, reason = evaluate_reflex(frame, time.time(), args.max_age, args.max_effort)
    print(f"{'OK' if ok else 'DENY'} reason={reason} sig={SIGNATURE}")
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
