#!/usr/bin/env python3
"""Verify scoped, expiring, replay-checked capability envelopes (no bearer tokens)."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import time
from pathlib import Path
from typing import Any

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"
DEFAULT_NONCE_STORE = Path.home() / ".wolf_capability_nonces.json"


def canonical_envelope_payload(env: dict[str, Any]) -> bytes:
    unsigned = {k: v for k, v in env.items() if k != "mac_hex"}
    return json.dumps(unsigned, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def load_nonce_store(store_path: Path, now_s: float) -> dict[str, float]:
    if not store_path.is_file():
        return {}
    raw = json.loads(store_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return {}
    return {str(k): float(v) for k, v in raw.items() if float(v) > now_s}


def save_nonce_store(store_path: Path, nonces: dict[str, float]) -> None:
    store_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = store_path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(nonces, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp_path.replace(store_path)


def verify_envelope(
    env: dict[str, Any],
    shared_key: bytes,
    nonce_store: dict[str, float],
    now_s: float | None = None,
    transport_suite: str = "mlkem768x25519-sha256",
) -> tuple[bool, str]:
    now = time.time() if now_s is None else now_s
    required = (
        "node_id",
        "resource_prefix",
        "verbs",
        "exp_unix",
        "nonce",
        "transport",
        "mac_hex",
    )
    for field in required:
        if field not in env:
            return False, f"MISSING_{field.upper()}"

    if str(env.get("transport", "")).strip() != transport_suite:
        return False, "TRANSPORT_MISMATCH"

    resource_prefix = str(env.get("resource_prefix", "")).strip()
    if not resource_prefix or "L3_Overwatch_Admin" in resource_prefix:
        return False, "FORBIDDEN_SCOPE"

    verbs = env.get("verbs")
    if not isinstance(verbs, list) or not verbs or any(not isinstance(v, str) or not v.strip() for v in verbs):
        return False, "INVALID_VERBS"

    nonce = str(env["nonce"]).strip()
    if not nonce:
        return False, "EMPTY_NONCE"
    if nonce in nonce_store:
        return False, "REPLAY_NONCE"

    try:
        exp_unix = float(env["exp_unix"])
    except (TypeError, ValueError):
        return False, "INVALID_EXPIRY"
    if now > exp_unix:
        return False, "ENVELOPE_EXPIRED"

    expected_mac = hmac.new(shared_key, canonical_envelope_payload(env), hashlib.sha256).hexdigest()
    provided_mac = str(env["mac_hex"]).strip().lower()
    if not hmac.compare_digest(expected_mac, provided_mac):
        return False, "MAC_MISMATCH"

    nonce_store[nonce] = exp_unix
    return True, "ALLOW"


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify a capability envelope JSON file.")
    parser.add_argument("--envelope", required=True, help="Path to envelope JSON.")
    parser.add_argument("--key-file", required=True, help="Path to node capability key file.")
    parser.add_argument(
        "--nonce-store",
        default=str(DEFAULT_NONCE_STORE),
        help="Path to persistent nonce replay ledger.",
    )
    parser.add_argument(
        "--transport",
        default="mlkem768x25519-sha256",
        help="Required transport suite identifier.",
    )
    args = parser.parse_args()

    now_s = time.time()
    env = json.loads(Path(args.envelope).expanduser().read_text(encoding="utf-8"))
    key_bytes = Path(args.key_file).expanduser().read_bytes().strip()
    store_path = Path(args.nonce_store).expanduser()
    nonces = load_nonce_store(store_path, now_s)

    ok, reason = verify_envelope(env, key_bytes, nonces, now_s=now_s, transport_suite=args.transport)
    if ok:
        save_nonce_store(store_path, nonces)
    print(f"{'OK' if ok else 'DENY'} reason={reason} sig={SIGNATURE}")
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
