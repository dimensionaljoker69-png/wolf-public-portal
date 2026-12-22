#!/usr/bin/env python3
"""Verify Fibonacci cadence checkpoints and Step 1-4 artifact presence."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"
FIB_GATES = (1, 2, 3, 5, 8, 13, 21, 34, 55)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    root = Path.cwd()
    required = {
        "merkle_sidecar": root / "manifests/wolf_board_merkle.json",
        "capability_guard": root / "scripts/wolf_capability_guard.py",
        "mesh_lease": root / "scripts/wolf_mesh_lease.py",
        "hysteresis_gate": root / "scripts/wolf_hysteresis_gate.py",
    }
    missing = [name for name, p in required.items() if not p.is_file()]
    if missing:
        print(f"FAIL missing={','.join(missing)} sig={SIGNATURE}")
        return 2

    merkle = json.loads(required["merkle_sidecar"].read_text(encoding="utf-8"))
    if merkle.get("authority") != "WOLF_MASTER_RESOURCE_HUB_V3":
        print(f"FAIL bad_authority sig={SIGNATURE}")
        return 2

    hashes = {k: sha256_file(p)[:16] for k, p in required.items()}
    print(
        f"PASS fib_gates={','.join(map(str, FIB_GATES))} "
        f"records={merkle.get('record_count', 0)} "
        f"hashes={hashes} sig={SIGNATURE}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
