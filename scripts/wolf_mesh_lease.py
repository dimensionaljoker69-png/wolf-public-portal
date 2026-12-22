#!/usr/bin/env python3
"""Manage short-TTL stigmergic route leases for the W.O.L.F. edge mesh."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"
DEFAULT_LEASE_FILE = Path.home() / ".wolf_mesh_leases.json"
DEFAULT_UDP_PORT = 4747


def load_leases(path: Path) -> dict[str, dict[str, Any]]:
    if not path.is_file():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return {}
    return {str(k): v for k, v in raw.items() if isinstance(v, dict)}


def save_leases(path: Path, leases: dict[str, dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(leases, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp_path.replace(path)


def prune_and_score(
    leases: dict[str, dict[str, Any]],
    now_s: float,
    flap_window_s: float = 60.0,
    max_flaps: int = 4,
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]], list[str]]:
    active: dict[str, dict[str, Any]] = {}
    ledger: dict[str, dict[str, Any]] = {}
    shed: list[str] = []

    for node_id, entry in leases.items():
        exp_unix = float(entry.get("exp_unix", 0.0))
        flaps = int(entry.get("flaps", 0))
        last_flap_unix = float(entry.get("last_flap_unix", 0.0))
        in_flap_window = (now_s - last_flap_unix) <= flap_window_s

        updated = dict(entry)
        if exp_unix <= now_s:
            shed.append(f"{node_id}:EXPIRED")
            updated["status"] = "EXPIRED"
            updated["route_weight"] = 0.0
            ledger[node_id] = updated
            continue
        if in_flap_window and flaps >= max_flaps:
            shed.append(f"{node_id}:FLAP_SHED")
            updated["status"] = "FLAP_SHED"
            updated["route_weight"] = 0.0
            ledger[node_id] = updated
            continue

        remaining = round(exp_unix - now_s, 3)
        rtt_ms = float(entry.get("rtt_ms", 999.0))
        weight = round(remaining / max(rtt_ms, 1.0), 6)
        updated["status"] = "ACTIVE"
        updated["remaining_s"] = remaining
        updated["route_weight"] = weight
        active[node_id] = updated
        ledger[node_id] = updated

    return active, ledger, shed


def upsert_lease(
    leases: dict[str, dict[str, Any]],
    node_id: str,
    ttl_s: float,
    rtt_ms: float,
    seq: int,
    port: int,
    now_s: float,
) -> dict[str, Any]:
    prev = leases.get(node_id, {})
    prev_seq = int(prev.get("seq", -1))
    flaps = int(prev.get("flaps", 0))
    last_flap_unix = float(prev.get("last_flap_unix", 0.0))

    if seq <= prev_seq:
        flaps += 1
        last_flap_unix = now_s

    record = {
        "node_id": node_id,
        "port": int(port),
        "seq": int(seq),
        "rtt_ms": float(rtt_ms),
        "exp_unix": now_s + max(float(ttl_s), 1.0),
        "updated_unix": now_s,
        "flaps": flaps,
        "last_flap_unix": last_flap_unix,
    }
    leases[node_id] = record
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description="Update and prune W.O.L.F. edge mesh leases.")
    parser.add_argument("--lease-file", default=str(DEFAULT_LEASE_FILE), help="Lease table JSON.")
    parser.add_argument("--node-id", help="Node identifier to advertise/refresh.")
    parser.add_argument("--ttl", type=float, default=15.0, help="Lease TTL in seconds.")
    parser.add_argument("--rtt-ms", type=float, default=12.0, help="Observed RTT in ms.")
    parser.add_argument("--seq", type=int, default=1, help="Monotonic sequence number.")
    parser.add_argument("--port", type=int, default=DEFAULT_UDP_PORT, help="Edge UDP port.")
    args = parser.parse_args()

    now_s = time.time()
    path = Path(args.lease_file).expanduser()
    leases = load_leases(path)

    if args.node_id:
        upsert_lease(leases, args.node_id, args.ttl, args.rtt_ms, args.seq, args.port, now_s)

    active, ledger, shed = prune_and_score(leases, now_s)
    save_leases(path, ledger)

    ranked = sorted(active.items(), key=lambda kv: kv[1]["route_weight"], reverse=True)
    order = ",".join(nid for nid, _ in ranked) if ranked else "NONE"
    shed_str = ",".join(shed) if shed else "NONE"
    print(f"OK active={len(active)} routes=[{order}] shed=[{shed_str}] sig={SIGNATURE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
