#!/usr/bin/env zsh
set -euo pipefail
LOG="${TMPDIR:-$HOME/tmp}/wolf_gate_last.log"
mkdir -p "$(dirname "$LOG")"
python3 scripts/wolf_fib_improve.py
python3 wolf_federation_gate.py --mode push 2>&1 | tee "$LOG" >/dev/null
python3 scripts/wolf_fib_ack_filter.py "$LOG" | tail -n 25
