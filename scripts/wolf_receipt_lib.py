#!/usr/bin/env python3
"""Shared atomic I/O and digest helpers for W.O.L.F. spine scripts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp_path.replace(path)


def emit_status(tag: str, ok: bool, **fields: Any) -> int:
    parts = [f"{k}={v}" for k, v in fields.items()]
    body = " ".join(parts)
    prefix = "OK" if ok else "FAIL"
    print(f"{prefix} {tag}" + (f" {body}" if body else "") + f" sig={SIGNATURE}")
    return 0 if ok else 2
