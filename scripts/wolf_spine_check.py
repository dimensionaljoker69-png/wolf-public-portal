#!/usr/bin/env python3
"""Read-only check across W.O.L.F. Merkle, quarantine, reflex, and Fibonacci gates."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"
ARTIFACTS = (
    "manifests/wolf_board_merkle.json",
    ".wolf_quarantine_manifest.json",
    "scripts/wolf_capability_guard.py",
    "scripts/wolf_mesh_lease.py",
    "scripts/wolf_hysteresis_gate.py",
    "scripts/wolf_fib_gate_extend.py",
    "scripts/wolf_quarantine_pin.py",
    "scripts/wolf_reflex_watchdog.py",
)


def main() -> int:
    root = Path.cwd()
    missing = [rel for rel in ARTIFACTS if not (root / rel).is_file()]
    if missing:
        print(f"FAIL missing={','.join(missing)} sig={SIGNATURE}")
        return 2

    q = json.loads((root / ".wolf_quarantine_manifest.json").read_text(encoding="utf-8"))
    pinned = len(q.get("entries", []))

    fib = subprocess.run(
        [sys.executable, "scripts/wolf_fib_gate_extend.py"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if fib.returncode != 0:
        print(f"FAIL fib_rc={fib.returncode} out={fib.stdout.strip()} sig={SIGNATURE}")
        return 2

    print(f"OK spine_artifacts={len(ARTIFACTS)} quarantine_pinned={pinned} fib=PASS sig={SIGNATURE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
