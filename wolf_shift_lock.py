# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DB = Path("wolf_shift_lock.db")


@dataclass
class ShiftEvent:
    event_type: str
    worker_id: str
    pay_class: str
    site_id: str
    hub_id: str
    payload: dict
    device_ts: str


class ShiftLockLedger:
    def __init__(self, db_path: Path = DEFAULT_DB) -> None:
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS shift_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                worker_id TEXT NOT NULL,
                pay_class TEXT NOT NULL,
                site_id TEXT NOT NULL,
                hub_id TEXT NOT NULL,
                device_ts TEXT NOT NULL,
                payload_json TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def append_event(
        self,
        event_type: str,
        worker_id: str,
        pay_class: str,
        site_id: str,
        hub_id: str,
        payload: dict,
    ) -> ShiftEvent:
        ts = datetime.now(timezone.utc).isoformat()
        self.conn.execute(
            """
            INSERT INTO shift_events (
                event_type, worker_id, pay_class, site_id, hub_id, device_ts, payload_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (event_type, worker_id, pay_class, site_id, hub_id, ts, json.dumps(payload)),
        )
        self.conn.commit()
        return ShiftEvent(event_type, worker_id, pay_class, site_id, hub_id, payload, ts)
