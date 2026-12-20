# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
W.O.L.F. Human Bypass & Direct Escalation Module.
Logs HUMAN_REQUEST, ESCALATION_CRITICAL, and OPERATOR_ACK events into
wolf_shift_lock.db without automated refusal.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from wolf_shift_lock import DEFAULT_DB, ShiftLockLedger


def _safe_int(value: object, default: int = -1) -> int:
    if value is None or isinstance(value, bool):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def request_human(
    ledger: ShiftLockLedger,
    worker_id: str,
    pay_class: str,
    site_id: str,
    hub_id: str,
    reason: str,
    contact_relay: str = "",
    urgent: bool = False,
) -> dict:
    event_type = "ESCALATION_CRITICAL" if urgent else "HUMAN_REQUEST"
    ev = ledger.append_event(
        event_type=event_type,
        worker_id=worker_id,
        pay_class=pay_class,
        site_id=site_id,
        hub_id=hub_id,
        payload={
            "bypassed_automation": True,
            "urgent": urgent,
            "reason": reason,
            "contact_relay": contact_relay,
            "status": "WAITING_FOR_HUMAN",
        },
    )
    return ev.__dict__


def ack_human_request(
    ledger: ShiftLockLedger,
    worker_id: str,
    pay_class: str,
    site_id: str,
    hub_id: str,
    target_event_id: int,
    operator_id: str,
    resolution_note: str,
) -> dict:
    ev = ledger.append_event(
        event_type="OPERATOR_ACK",
        worker_id=worker_id,
        pay_class=pay_class,
        site_id=site_id,
        hub_id=hub_id,
        payload={
            "target_event_id": target_event_id,
            "operator_id": operator_id,
            "resolution_note": resolution_note,
            "status": "CLAIMED_BY_HUMAN",
        },
    )
    return ev.__dict__


def list_unclaimed(ledger: ShiftLockLedger) -> list[dict]:
    rows = ledger.conn.execute(
        """
        SELECT event_id, event_type, worker_id, device_ts, site_id, hub_id, payload_json
        FROM shift_events
        WHERE event_type IN ('HUMAN_REQUEST', 'ESCALATION_CRITICAL', 'OPERATOR_ACK')
        ORDER BY event_id ASC
        """
    ).fetchall()

    acked_ids: set[int] = set()
    for row in rows:
        if row["event_type"] == "OPERATOR_ACK":
            try:
                payload = json.loads(row["payload_json"])
            except (TypeError, json.JSONDecodeError):
                continue
            if isinstance(payload, dict):
                target_id = _safe_int(payload.get("target_event_id"), default=-1)
                if target_id >= 0:
                    acked_ids.add(target_id)

    unclaimed: list[dict] = []
    for row in rows:
        event_id = _safe_int(row["event_id"], default=-1)
        if row["event_type"] in ("HUMAN_REQUEST", "ESCALATION_CRITICAL") and event_id not in acked_ids:
            try:
                payload = json.loads(row["payload_json"])
            except (TypeError, json.JSONDecodeError):
                payload = {"_raw_payload": row["payload_json"], "_parse_error": True}
            unclaimed.append(
                {
                    "event_id": event_id,
                    "event_type": row["event_type"],
                    "worker_id": row["worker_id"],
                    "device_ts": row["device_ts"],
                    "site_id": row["site_id"],
                    "hub_id": row["hub_id"],
                    "payload": payload,
                }
            )
    return unclaimed


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="W.O.L.F. Direct Human Bypass CLI")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_req = sub.add_parser("reach", help="Bypass automated gates and reach a human directly")
    p_req.add_argument("--worker", required=True)
    p_req.add_argument("--pay-class", choices=["W2", "1099"], default="W2")
    p_req.add_argument("--site", required=True)
    p_req.add_argument("--hub", required=True)
    p_req.add_argument("--reason", required=True)
    p_req.add_argument("--relay", default="")
    p_req.add_argument("--urgent", action="store_true")

    p_ack = sub.add_parser("ack", help="Claim/acknowledge an open human request")
    p_ack.add_argument("--event-id", type=int, required=True)
    p_ack.add_argument("--worker", required=True)
    p_ack.add_argument("--pay-class", choices=["W2", "1099"], default="W2")
    p_ack.add_argument("--site", required=True)
    p_ack.add_argument("--hub", required=True)
    p_ack.add_argument("--operator", default="dimensional")
    p_ack.add_argument("--note", default="On it.")

    sub.add_parser("queue", help="List all unclaimed human requests")

    args = parser.parse_args(argv)
    db_path = Path(args.db).resolve()
    print(f"[db] {db_path}", file=sys.stderr)
    ledger = ShiftLockLedger(db_path)

    if args.cmd == "reach":
        print(
            json.dumps(
                request_human(
                    ledger,
                    worker_id=args.worker,
                    pay_class=args.pay_class,
                    site_id=args.site,
                    hub_id=args.hub,
                    reason=args.reason,
                    contact_relay=args.relay,
                    urgent=args.urgent,
                ),
                indent=2,
            )
        )
    elif args.cmd == "ack":
        print(
            json.dumps(
                ack_human_request(
                    ledger,
                    worker_id=args.worker,
                    pay_class=args.pay_class,
                    site_id=args.site,
                    hub_id=args.hub,
                    target_event_id=args.event_id,
                    operator_id=args.operator,
                    resolution_note=args.note,
                ),
                indent=2,
            )
        )
    elif args.cmd == "queue":
        print(json.dumps(list_unclaimed(ledger), indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
