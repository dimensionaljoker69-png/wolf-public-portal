#!/usr/bin/env python3
"""Behavioral self-test for W.O.L.F. Step 2-4 and Step 7 gates in an isolated temp dir."""

from __future__ import annotations

import hashlib
import hmac
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"


def sign_envelope(env: dict[str, object], key_bytes: bytes) -> str:
    unsigned = {k: v for k, v in env.items() if k != "mac_hex"}
    payload = json.dumps(unsigned, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hmac.new(key_bytes, payload, hashlib.sha256).hexdigest()


def run_cmd(args: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    out = (proc.stdout or proc.stderr).strip()
    return proc.returncode, out


def main() -> int:
    root = Path.cwd()
    now = time.time()
    failures: list[str] = []

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # 1. Capability guard: ALLOW -> REPLAY DENY -> ADMIN SCOPE DENY
        key_file = tmp / "node.key"
        key_bytes = b"wolf-test-key-v1"
        key_file.write_bytes(key_bytes)
        nonce_store = tmp / "nonces.json"

        env_ok: dict[str, object] = {
            "node_id": "node-alpha",
            "resource_prefix": "/api/public",
            "verbs": ["read"],
            "exp_unix": now + 120,
            "nonce": "nonce-001",
            "transport": "mlkem768x25519-sha256",
        }
        env_ok["mac_hex"] = sign_envelope(env_ok, key_bytes)
        env_path = tmp / "env_ok.json"
        env_path.write_text(json.dumps(env_ok), encoding="utf-8")

        rc, out = run_cmd(
            [sys.executable, "scripts/wolf_capability_guard.py", "--envelope", str(env_path), "--key-file", str(key_file), "--nonce-store", str(nonce_store)],
            root,
        )
        if rc != 0:
            failures.append(f"cap_allow:{rc}:{out}")

        rc, out = run_cmd(
            [sys.executable, "scripts/wolf_capability_guard.py", "--envelope", str(env_path), "--key-file", str(key_file), "--nonce-store", str(nonce_store)],
            root,
        )
        if rc == 0 or "REPLAY_NONCE" not in out:
            failures.append(f"cap_replay:{rc}:{out}")

        env_admin: dict[str, object] = {
            "node_id": "node-alpha",
            "resource_prefix": "L3_Overwatch_Admin/secret",
            "verbs": ["read"],
            "exp_unix": now + 120,
            "nonce": "nonce-002",
            "transport": "mlkem768x25519-sha256",
        }
        env_admin["mac_hex"] = sign_envelope(env_admin, key_bytes)
        env_admin_path = tmp / "env_admin.json"
        env_admin_path.write_text(json.dumps(env_admin), encoding="utf-8")

        rc, out = run_cmd(
            [sys.executable, "scripts/wolf_capability_guard.py", "--envelope", str(env_admin_path), "--key-file", str(key_file), "--nonce-store", str(nonce_store)],
            root,
        )
        if rc == 0 or "FORBIDDEN_SCOPE" not in out:
            failures.append(f"cap_admin:{rc}:{out}")

        # 2. Mesh lease: upsert + flap detection
        lease_file = tmp / "leases.json"
        for seq in (1, 1, 1, 1, 1):
            rc, out = run_cmd(
                [sys.executable, "scripts/wolf_mesh_lease.py", "--lease-file", str(lease_file), "--node-id", "node-flap", "--ttl", "30", "--rtt-ms", "15", "--seq", str(seq)],
                root,
            )
            if rc != 0:
                failures.append(f"lease_upsert:{rc}:{out}")
        leases_data = json.loads(lease_file.read_text(encoding="utf-8"))
        if int(leases_data.get("node-flap", {}).get("flaps", 0)) < 4:
            failures.append(f"lease_flap_count:{leases_data}")

        # 3. Hysteresis gate: max_depth trip
        hyst_state = tmp / "hyst.json"
        rc, out = run_cmd(
            [sys.executable, "scripts/wolf_hysteresis_gate.py", "--state-file", str(hyst_state), "--load", "0.9", "--depth", "5", "--writes", "1", "--max-depth", "2"],
            root,
        )
        if rc == 0 or "MAX_DEPTH_EXCEEDED" not in out:
            failures.append(f"hyst_depth:{rc}:{out}")

        # 4. Reflex watchdog: stale heartbeat deny
        frame_path = tmp / "frame.json"
        frame_path.write_text(json.dumps({"cmd_unix": now - 10.0, "effort": 0.2, "estop_latched": False}), encoding="utf-8")
        rc, out = run_cmd(
            [sys.executable, "scripts/wolf_reflex_watchdog.py", "--frame", str(frame_path)],
            root,
        )
        if rc == 0 or "STALE_HEARTBEAT" not in out:
            failures.append(f"reflex_stale:{rc}:{out}")

    if failures:
        print(f"FAIL checks={len(failures)} details={failures} sig={SIGNATURE}")
        return 2

    print(f"OK selftest=PASS checks=6 isolated_tmp=TRUE sig={SIGNATURE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
