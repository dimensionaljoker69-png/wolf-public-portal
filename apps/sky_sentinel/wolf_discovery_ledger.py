#!/usr/bin/env python3
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
W.O.L.F. Sky Sentinel — Sole-Credit Discovery Receipt Ledger & TNS Exporter
Chains verifiable, timestamped discovery receipts (ICRS RA/Dec, UTC, MJD, SHA-256)
with sole finder attribution and zero forced co-credit.
"""

import argparse
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DB_PATH = Path.home() / "git_prod" / "Zeus" / "wolf_sky_sentinel.db"
LEDGER_PATH = Path.home() / ".wolf_discovery_ledger.jsonl"
EXPORT_DIR = Path.home() / "git_prod" / "Zeus" / "apps" / "sky_sentinel" / "receipts"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def iso_to_mjd(utc_iso: str) -> float:
    clean = utc_iso.replace("Z", "+00:00")
    dt = datetime.fromisoformat(clean)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    # Unix epoch (1970-01-01T00:00:00Z) == MJD 40587.0
    return 40587.0 + (dt.timestamp() / 86400.0)


def get_prev_hash(ledger_path: Path) -> str:
    if not ledger_path.exists():
        return "GENESIS_0000000000000000"
    last_line = ""
    with ledger_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                last_line = line.strip()
    if not last_line:
        return "GENESIS_0000000000000000"
    try:
        return json.loads(last_line).get("receipt_sha256", "GENESIS_0000000000000000")
    except json.JSONDecodeError:
        return "GENESIS_0000000000000000"


def init_ledger_table(conn: sqlite3.Connection) -> None:
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS discovery_receipts (
            receipt_id TEXT PRIMARY KEY,
            object_id TEXT NOT NULL,
            display_name TEXT,
            discoverer_name TEXT NOT NULL,
            discoverer_orcid TEXT,
            ra_deg REAL NOT NULL,
            dec_deg REAL NOT NULL,
            discovery_utc TEXT NOT NULL,
            discovery_mjd REAL NOT NULL,
            spectrum_band TEXT NOT NULL,
            mag_or_flux REAL,
            source_stream TEXT NOT NULL,
            evidence_sha256 TEXT NOT NULL,
            prev_receipt_sha256 TEXT NOT NULL,
            receipt_sha256 TEXT NOT NULL,
            notes TEXT
        )
        """
    )
    conn.commit()


def sha256_canonical(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def record_discovery(
    *,
    object_id: str,
    discoverer_name: str,
    ra_deg: float,
    dec_deg: float,
    spectrum_band: str,
    source_stream: str,
    mag_or_flux: float | None = None,
    display_name: str = "",
    discoverer_orcid: str = "",
    discovery_utc: str | None = None,
    notes: str = "",
    db_path: Path = DB_PATH,
    ledger_path: Path = LEDGER_PATH,
    export_dir: Path = EXPORT_DIR,
) -> dict[str, Any]:
    ts_utc = discovery_utc or utc_now_iso()
    mjd = round(iso_to_mjd(ts_utc), 7)

    evidence_payload = {
        "object_id": object_id,
        "discoverer_name": discoverer_name,
        "discoverer_orcid": discoverer_orcid,
        "ra_deg": round(float(ra_deg), 7),
        "dec_deg": round(float(dec_deg), 7),
        "discovery_utc": ts_utc,
        "discovery_mjd": mjd,
        "spectrum_band": spectrum_band,
        "mag_or_flux": mag_or_flux,
        "source_stream": source_stream,
    }
    evidence_sha256 = sha256_canonical(evidence_payload)
    prev_hash = get_prev_hash(ledger_path)

    receipt_core = {
        **evidence_payload,
        "display_name": display_name or object_id,
        "notes": notes,
        "prev_receipt_sha256": prev_hash,
        "evidence_sha256": evidence_sha256,
        "signature": "🌀🧬🙃☯️🫠🧬🌀#I8A🍎",
    }
    receipt_sha256 = sha256_canonical(receipt_core)
    receipt_id = f"WOLF-DISC-{receipt_sha256[:12].upper()}"

    full_receipt = {
        "receipt_id": receipt_id,
        **receipt_core,
        "receipt_sha256": receipt_sha256,
    }

    # 1. Persist to SQLite WAL
    conn = sqlite3.connect(db_path)
    try:
        init_ledger_table(conn)
        conn.execute(
            """
            INSERT OR REPLACE INTO discovery_receipts (
                receipt_id, object_id, display_name, discoverer_name, discoverer_orcid,
                ra_deg, dec_deg, discovery_utc, discovery_mjd, spectrum_band,
                mag_or_flux, source_stream, evidence_sha256, prev_receipt_sha256,
                receipt_sha256, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                receipt_id,
                object_id,
                full_receipt["display_name"],
                discoverer_name,
                discoverer_orcid,
                evidence_payload["ra_deg"],
                evidence_payload["dec_deg"],
                ts_utc,
                mjd,
                spectrum_band,
                mag_or_flux,
                source_stream,
                evidence_sha256,
                prev_hash,
                receipt_sha256,
                notes,
            ),
        )
        conn.commit()
    finally:
        conn.close()

    # 2. Append to immutable JSONL receipt chain
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with ledger_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(full_receipt, sort_keys=True) + "\n")

    # 3. Export TNS-style clearinghouse packet
    tns_packet = {
        "at_report": {
            "ra": {"value": evidence_payload["ra_deg"], "error": 0.5, "units": "arcsec"},
            "dec": {"value": evidence_payload["dec_deg"], "error": 0.5, "units": "arcsec"},
            "discovery_datetime": ts_utc,
            "discovery_mjd": mjd,
            "internal_name": object_id,
            "atlas_display_name": full_receipt["display_name"],
            "reporter_sole_credit": discoverer_name,
            "reporter_orcid": discoverer_orcid or None,
            "spectrum_band": spectrum_band,
            "flux_or_mag": mag_or_flux,
            "source_stream": source_stream,
            "wolf_receipt_id": receipt_id,
            "wolf_receipt_sha256": receipt_sha256,
        }
    }
    export_dir.mkdir(parents=True, exist_ok=True)
    out_file = export_dir / f"{receipt_id}_tns.json"
    out_file.write_text(json.dumps(tns_packet, indent=2) + "\n", encoding="utf-8")

    return {"receipt": full_receipt, "tns_export": str(out_file)}


def main() -> None:
    parser = argparse.ArgumentParser(description="W.O.L.F. Sole-Credit Discovery Receipt Ledger")
    sub = parser.add_subparsers(dest="cmd", required=True)

    rec = sub.add_parser("mint", help="Mint a sole-credit discovery receipt and TNS packet")
    rec.add_argument("--object-id", required=True)
    rec.add_argument("--discoverer", required=True, help="Sole discoverer name/callsign")
    rec.add_argument("--orcid", default="", help="Optional ORCID iD")
    rec.add_argument("--ra", type=float, required=True, help="ICRS Right Ascension (deg)")
    rec.add_argument("--dec", type=float, required=True, help="ICRS Declination (deg)")
    rec.add_argument("--band", default="optical", help="optical | radio | ir | xray")
    rec.add_argument("--stream", default="manual_sentinel", help="Data stream source")
    rec.add_argument("--mag", type=float, default=None, help="Magnitude or flux density")
    rec.add_argument("--name", default="", help="Custom Atlas display nickname")
    rec.add_argument("--notes", default="")

    sub.add_parser("list", help="List recorded sole-credit discovery receipts")
    sub.add_parser("init", help="Initialize discovery_receipts table in wolf_sky_sentinel.db")

    args = parser.parse_args()
    if args.cmd == "init":
        conn = sqlite3.connect(DB_PATH)
        init_ledger_table(conn)
        conn.close()
        print(f"[OK] discovery_receipts table ready in {DB_PATH}")
    elif args.cmd == "mint":
        res = record_discovery(
            object_id=args.object_id,
            discoverer_name=args.discoverer,
            discoverer_orcid=args.orcid,
            ra_deg=args.ra,
            dec_deg=args.dec,
            spectrum_band=args.band,
            source_stream=args.stream,
            mag_or_flux=args.mag,
            display_name=args.name,
            notes=args.notes,
        )
        print(json.dumps(res, indent=2))
    elif args.cmd == "list":
        conn = sqlite3.connect(DB_PATH)
        init_ledger_table(conn)
        rows = conn.execute(
            "SELECT receipt_id, object_id, discoverer_name, ra_deg, dec_deg, discovery_mjd, spectrum_band "
            "FROM discovery_receipts ORDER BY discovery_mjd DESC"
        ).fetchall()
        conn.close()
        for r in rows:
            print(f"{r[0]} | {r[1]} | finder={r[2]} | RA={r[3]} Dec={r[4]} | MJD={r[5]} | band={r[6]}")


if __name__ == "__main__":
    main()
