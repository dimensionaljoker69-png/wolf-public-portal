#!/usr/bin/env python3
"""Export a PII-scrubbed MUFON report card from wolf_sky_sentinel.db."""

import argparse
import json
import sqlite3
from pathlib import Path

DB_DEFAULT = Path("wolf_sky_sentinel.db")


def round_coord(val, precision=1):
    if val is None:
        return "APPROX"
    try:
        return f"{round(float(val), precision):.{precision}f}"
    except (TypeError, ValueError):
        return "APPROX"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default=str(DB_DEFAULT))
    parser.add_argument("--id", type=int, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    db_path = Path(args.db)
    if not db_path.exists():
        print(f"[SKIP] Missing {db_path}")
        return 0

    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    tables = {r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    target = next((t for t in ("sightings", "events", "detections") if t in tables), None)
    if not target:
        print("[SKIP] No sightings/events/detections table found")
        return 0

    if args.id is not None:
        row = cur.execute(f"SELECT * FROM {target} WHERE id = ?", (args.id,)).fetchone()
    else:
        row = cur.execute(f"SELECT * FROM {target} ORDER BY rowid DESC LIMIT 1").fetchone()

    if not row:
        print("[SKIP] No records found")
        return 0

    data = dict(row)
    payload = {
        "source": "W.O.L.F. Sky Sentinel (manual export)",
        "utc_timestamp": data.get("utc_ts") or data.get("timestamp") or "UNSET",
        "approx_lat": round_coord(data.get("lat")),
        "approx_lon": round_coord(data.get("lon")),
        "bearing_deg": data.get("azimuth_deg", "UNSET"),
        "elevation_deg": data.get("elevation_deg", "UNSET"),
        "duration_sec": data.get("duration_sec", "UNSET"),
        "sat_correlator": data.get("sat_match") or "CHECK_STARLINK_LEO",
        "notes": "PII scrubbed; verify aircraft/sat/weather before MUFON web form entry.",
    }

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        for k, v in payload.items():
            print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
