#!/usr/bin/env python3
"""Pin SHA-256 digests for untracked/drift artifacts without deleting them."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"
TARGETS = (
    "apps/sky_sentinel/telemetry.json",
    ".wolf_lineage_blocklist.json",
    "check_aeries_gate.py",
    ".backups",
)


def digest_path(p: Path) -> dict[str, object]:
    if not p.exists():
        return {"path": str(p), "status": "MISSING"}
    if p.is_file():
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        return {"path": str(p), "status": "FILE", "sha256": h, "bytes": p.stat().st_size}
    files = sorted(f for f in p.rglob("*") if f.is_file())
    h = hashlib.sha256()
    total_bytes = 0
    for f in files:
        h.update(str(f.relative_to(p)).encode("utf-8"))
        data = f.read_bytes()
        total_bytes += len(data)
        h.update(hashlib.sha256(data).digest())
    return {
        "path": str(p),
        "status": "DIR",
        "file_count": len(files),
        "bytes": total_bytes,
        "sha256": h.hexdigest(),
    }


def main() -> int:
    root = Path.cwd()
    entries = [digest_path(root / rel) for rel in TARGETS]
    out = {
        "signature": SIGNATURE,
        "pinned_unix": time.time(),
        "policy": "QUARANTINE_PIN_ONLY_NO_DELETE",
        "entries": entries,
    }
    out_path = root / ".wolf_quarantine_manifest.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    summary = ", ".join(f"{e['path']}:{e['status']}" for e in entries)
    print(f"OK pinned={out_path.name} [{summary}] sig={SIGNATURE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
