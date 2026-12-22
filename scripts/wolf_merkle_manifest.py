#!/usr/bin/env python3
"""Build a deterministic SHA-256 Merkle manifest for wolf_board_consolidated.json."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_hex(data: str | bytes) -> str:
    raw = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()


def compute_merkle_root(leaf_hashes: list[str]) -> str:
    if not leaf_hashes:
        return sha256_hex("EMPTY_MANIFEST")
    level = list(leaf_hashes)
    while len(level) > 1:
        nxt: list[str] = []
        for i in range(0, len(level), 2):
            left = level[i]
            right = level[i + 1] if i + 1 < len(level) else left
            nxt.append(sha256_hex(f"{left}:{right}"))
        level = nxt
    return level[0]


def load_records(manifest_path: Path) -> list[dict[str, Any]]:
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict) and isinstance(payload.get("records"), list):
        records = payload["records"]
    else:
        raise ValueError("Manifest must be a list or an object with a 'records' list.")

    filtered: list[dict[str, Any]] = []
    for rec in records:
        if not isinstance(rec, dict):
            continue
        tier = str(rec.get("tier", rec.get("clearance", ""))).strip()
        if tier == "L3_Overwatch_Admin":
            continue
        filtered.append(rec)
    return filtered


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Merkle manifest proof.")
    parser.add_argument(
        "--manifest",
        default="manifests/wolf_board_consolidated.json",
        help="Path to consolidated board JSON.",
    )
    parser.add_argument(
        "--out",
        default="manifests/wolf_board_merkle.json",
        help="Output path for Merkle sidecar.",
    )
    args = parser.parse_args()

    manifest_path = Path(args.manifest).expanduser().resolve()
    out_path = Path(args.out).expanduser().resolve()

    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")

    records = load_records(manifest_path)
    leaves = [
        {
            "index": idx,
            "id": str(rec.get("id", rec.get("org", f"row-{idx}"))),
            "hash": sha256_hex(canonical_json(rec)),
        }
        for idx, rec in enumerate(records)
    ]
    leaf_hashes = [item["hash"] for item in leaves]
    merkle_root = compute_merkle_root(leaf_hashes)

    sidecar = {
        "signature": SIGNATURE,
        "authority": "WOLF_MASTER_RESOURCE_HUB_V3",
        "algorithm": "SHA-256",
        "manifest_sha256": sha256_hex(manifest_path.read_bytes()),
        "record_count": len(records),
        "merkle_root": merkle_root,
        "leaves": leaves,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
    print(f"OK merkle_root={merkle_root} records={len(records)} out={out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
