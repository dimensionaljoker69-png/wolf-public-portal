# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
#!/usr/bin/env python3
"""
W.O.L.F. Sky Sentinel — SkyWatch / SkySheets Mass-Ingest Cleaner & Bidirectional Bridge
Uses astropy/cdshealpix when available and falls back automatically to pure-Python
spherical trigonometry and HEALPix Nside=512 indexing for bare Termux python3 shells.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import sqlite3
import urllib.error
import urllib.request
from datetime import datetime, timezone

try:
    import astropy.units as u
    from astropy.coordinates import SkyCoord

    HAS_ASTROPY = True
except ModuleNotFoundError:
    HAS_ASTROPY = False

try:
    from cdshealpix import lonlat_to_healpix

    HAS_CDSHEALPIX = True
except ModuleNotFoundError:
    HAS_CDSHEALPIX = False

def _load_wolf_env() -> None:
    p = os.path.expanduser("~/.config/wolf/skywatch.env")
    if not os.path.isfile(p):
        return
    with open(p, "r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

_load_wolf_env()

DB_PATH = os.getenv("WOLF_SKY_DB", "wolf_sky_sentinel.db")
SKYWATCH_EXEC_URL = os.getenv(
    "WOLF_SKYWATCH_EXEC_URL",
    "https://script.google.com/macros/s/AKfycbwEHJLEwsrM2LW_cVpjdLhPdwc4iGb48dMzW4i99xU6oH9rjOqI4-KtZhSn5EjlnwLr/exec",
).strip()
NODE_ORIGIN_ID = os.getenv("WOLF_NODE_ID", "CITADEL_BASE").strip()

DRONE4_COLUMNS = [
    "COMMAND_SIGNAL",
    "TIMESTAMP_LOG",
    "ORIGIN_ID",
    "DATA_PAYLOAD",
    "SYSTEM_STATUS",
    "GPS_COORDINATES",
    "IMAGE_ASSET_ID",
    "CONTACT_INTEL",
    "RESOURCE_TAGS",
    "FLEX_VAULT",
]

_RA_DEC_PAIR_RE = re.compile(
    r"RA\s*([0-9hHmMsS:.+\-\s]+?)\s*(?:\||,|;)\s*Dec\s*([0-9dDmMsS°′″':.+\-\s]+)",
    re.IGNORECASE,
)
_RA_ONLY_RE = re.compile(r"RA\s*([0-9hHmMsS:.+\-\s]+)", re.IGNORECASE)
_DEC_ONLY_RE = re.compile(r"Dec\s*([0-9dDmMsS°′″':.+\-\s]+)", re.IGNORECASE)


def angular_sep_arcsec(ra1_deg: float, dec1_deg: float, ra2_deg: float, dec2_deg: float) -> float:
    """Exact Vincenty spherical separation in arcseconds."""
    if HAS_ASTROPY:
        c1 = SkyCoord(ra=ra1_deg * u.deg, dec=dec1_deg * u.deg, frame="icrs")
        c2 = SkyCoord(ra=ra2_deg * u.deg, dec=dec2_deg * u.deg, frame="icrs")
        return float(c1.separation(c2).arcsec)

    a1 = math.radians(ra1_deg)
    d1 = math.radians(dec1_deg)
    a2 = math.radians(ra2_deg)
    d2 = math.radians(dec2_deg)
    da = a2 - a1

    sin_d1, cos_d1 = math.sin(d1), math.cos(d1)
    sin_d2, cos_d2 = math.sin(d2), math.cos(d2)
    sin_da, cos_da = math.sin(da), math.cos(da)

    y = math.hypot(cos_d2 * sin_da, cos_d1 * sin_d2 - sin_d1 * cos_d2 * cos_da)
    x = sin_d1 * sin_d2 + cos_d1 * cos_d2 * cos_da
    return math.degrees(math.atan2(y, x)) * 3600.0


def sky_to_healpix_n9(ra_deg: float, dec_deg: float) -> int:
    """Returns HEALPix pixel index at depth=9 (Nside=512)."""
    if HAS_CDSHEALPIX and HAS_ASTROPY:
        return int(lonlat_to_healpix(ra_deg * u.deg, dec_deg * u.deg, depth=9))

    nside = 512
    npix = 12 * nside * nside
    theta = math.pi * 0.5 - math.radians(dec_deg)
    z = math.cos(theta)
    za = abs(z)
    phi = math.radians(ra_deg) % (2.0 * math.pi)
    tt = phi / (math.pi * 0.5)

    if za <= 2.0 / 3.0:
        temp1 = nside * (0.5 + tt)
        temp2 = nside * z * 0.75
        jp = int(temp1 - temp2)
        jm = int(temp1 + temp2)
        ir = nside + 1 + jp - jm
        kshift = 1 - (ir & 1)
        ip = (jp + jm - nside + kshift + 1) // 2 + 1
        if ip > 4 * nside:
            ip -= 4 * nside
        return 2 * nside * (nside - 1) + 4 * nside * (ir - 1) + ip - 1

    tp = tt - int(tt)
    tmp = nside * math.sqrt(3.0 * (1.0 - za))
    jp = int(tp * tmp)
    jm = int((1.0 - tp) * tmp)
    ir = jp + jm + 1
    ip = int(tt * ir) + 1
    if ip > 4 * ir:
        ip -= 4 * ir
    if z > 0.0:
        return 2 * ir * (ir - 1) + ip - 1
    return npix - 2 * ir * (ir + 1) + ip - 1


def _parse_hms_to_deg(raw_ra: str) -> float | None:
    nums = [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?", raw_ra)]
    if not nums:
        return None
    sign = -1.0 if raw_ra.strip().startswith("-") or nums[0] < 0 else 1.0
    h = abs(nums[0])
    m = nums[1] if len(nums) > 1 else 0.0
    s = nums[2] if len(nums) > 2 else 0.0
    if h >= 24.0 or m >= 60.0 or s >= 60.0:
        return None
    deg = (sign * (h + m / 60.0 + s / 3600.0) * 15.0) % 360.0
    return deg if math.isfinite(deg) else None


def _parse_dms_to_deg(raw_dec: str) -> float | None:
    nums = [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?", raw_dec)]
    if not nums:
        return None
    sign = -1.0 if raw_dec.strip().startswith("-") or nums[0] < 0 else 1.0
    d = abs(nums[0])
    m = nums[1] if len(nums) > 1 else 0.0
    s = nums[2] if len(nums) > 2 else 0.0
    if d > 90.0 or m >= 60.0 or s >= 60.0:
        return None
    deg = sign * (d + m / 60.0 + s / 3600.0)
    return deg if (math.isfinite(deg) and -90.0 <= deg <= 90.0) else None


def init_bridge_db(db_path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA busy_timeout=10000;")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transient_candidates (
            object_id TEXT PRIMARY KEY,
            broker TEXT NOT NULL,
            ra_deg REAL NOT NULL,
            dec_deg REAL NOT NULL,
            healpix_n9 INTEGER NOT NULL,
            ndet INTEGER NOT NULL,
            first_mjd REAL,
            last_mjd REAL,
            mean_mag REAL,
            deltamag REAL,
            in_ground_blind_spot INTEGER NOT NULL,
            anomaly_score REAL NOT NULL,
            cerberus_triage TEXT,
            ingested_utc TEXT NOT NULL
        );
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS skywatch_sheet_log (
            row_hash TEXT PRIMARY KEY,
            source_sheet TEXT NOT NULL,
            raw_timestamp TEXT,
            signal_type TEXT,
            target_label TEXT,
            ra_deg REAL,
            dec_deg REAL,
            healpix_n9 INTEGER,
            clean_status TEXT NOT NULL,
            promoted_object_id TEXT,
            pushed_to_drone4 INTEGER NOT NULL DEFAULT 0,
            processed_utc TEXT NOT NULL
        );
        """
    )
    conn.commit()
    return conn


def parse_sky_coordinates(
    raw_text: str,
    known_targets: dict[str, tuple[float, float]],
    target_label: str = "",
) -> tuple[float | None, float | None, str]:
    text = raw_text.strip()
    pair_match = _RA_DEC_PAIR_RE.search(text)
    if pair_match:
        ra_deg = _parse_hms_to_deg(pair_match.group(1))
        dec_deg = _parse_dms_to_deg(pair_match.group(2))
        if ra_deg is not None and dec_deg is not None:
            return ra_deg, dec_deg, "CLEAN_SEXAGESIMAL"

    dec_nums = re.findall(r"[-+]?\d+\.\d+", text)
    if len(dec_nums) >= 2:
        try:
            r_val = float(dec_nums[0])
            d_val = float(dec_nums[1])
            if 0.0 <= r_val <= 360.0 and -90.0 <= d_val <= 90.0:
                return r_val, d_val, "CLEAN_DECIMAL"
        except ValueError:
            pass

    ra_only = _RA_ONLY_RE.search(text)
    dec_only = _DEC_ONLY_RE.search(text)
    if ra_only and not dec_only:
        ra_deg = _parse_hms_to_deg(ra_only.group(1))
        label_key = target_label.strip().lower()
        if ra_deg is not None and label_key in known_targets:
            _, cached_dec = known_targets[label_key]
            return ra_deg, cached_dec, "BACKFILLED_DEC"
        return None, None, "MISSING_DEC"

    return None, None, "UNPARSEABLE_COORDS"


def clean_and_ingest_rows(
    conn: sqlite3.Connection,
    rows: list[list[str]],
    source_sheet: str = "SkyWatch_Sheet",
    dedup_arcsec: float = 5.0,
) -> dict[str, int]:
    now_utc = datetime.now(timezone.utc).isoformat()
    stats = {"total": 0, "promoted": 0, "deduped": 0, "rejected": 0}

    known_targets: dict[str, tuple[float, float]] = {}
    for lbl, r_deg, d_deg in conn.execute(
        """
        SELECT target_label, ra_deg, dec_deg
        FROM skywatch_sheet_log
        WHERE ra_deg IS NOT NULL AND dec_deg IS NOT NULL AND target_label != ''
        """
    ).fetchall():
        known_targets[str(lbl).strip().lower()] = (float(r_deg), float(d_deg))

    existing_coords: list[tuple[str, float, float]] = [
        (str(r[0]), float(r[1]), float(r[2]))
        for r in conn.execute(
            "SELECT object_id, ra_deg, dec_deg FROM transient_candidates"
        ).fetchall()
    ]

    for raw_cells in rows:
        cells = [c.strip() for c in raw_cells if c is not None]
        if not any(cells):
            continue
        if cells[0].upper() in ("COMMAND_SIGNAL", "TIMESTAMP", "TIMESTAMP_LOG"):
            continue

        stats["total"] += 1
        row_hash = hashlib.sha256(
            f"{source_sheet}|{'|'.join(cells)}".encode("utf-8")
        ).hexdigest()[:24]

        joined_row = " | ".join(cells)
        raw_ts = cells[0] if len(cells) > 0 else ""
        sig_type = cells[1] if len(cells) > 1 else "SKY_SIGNAL"

        target_label = ""
        for cell in cells[2:]:
            if not _RA_ONLY_RE.search(cell) and not cell.startswith("HANDSHAKE"):
                if not cell.isdigit() and len(cell) > 2:
                    target_label = cell
                    break

        ra_deg, dec_deg, clean_status = parse_sky_coordinates(
            joined_row, known_targets, target_label=target_label
        )

        if ra_deg is None or dec_deg is None:
            stats["rejected"] += 1
            conn.execute(
                """
                INSERT OR REPLACE INTO skywatch_sheet_log (
                    row_hash, source_sheet, raw_timestamp, signal_type,
                    target_label, ra_deg, dec_deg, healpix_n9,
                    clean_status, promoted_object_id, processed_utc
                ) VALUES (?, ?, ?, ?, ?, NULL, NULL, NULL, ?, NULL, ?)
                """,
                (row_hash, source_sheet, raw_ts, sig_type, target_label, clean_status, now_utc),
            )
            continue

        if target_label:
            known_targets[target_label.strip().lower()] = (ra_deg, dec_deg)

        hpx9 = sky_to_healpix_n9(ra_deg, dec_deg)

        matched_existing_id: str | None = None
        best_sep = dedup_arcsec + 1.0
        for ex_id, ex_ra, ex_dec in existing_coords:
            sep = angular_sep_arcsec(ra_deg, dec_deg, ex_ra, ex_dec)
            if sep <= dedup_arcsec and sep < best_sep:
                best_sep = sep
                matched_existing_id = ex_id

        if matched_existing_id:
            stats["deduped"] += 1
            conn.execute(
                """
                UPDATE transient_candidates
                SET ndet = ndet + 1, ingested_utc = ?
                WHERE object_id = ?
                """,
                (now_utc, matched_existing_id),
            )
            promoted_id = matched_existing_id
            final_status = f"{clean_status}_DEDUPED"
        else:
            slug = re.sub(r"[^A-Za-z0-9]+", "_", target_label).strip("_")[:24]
            promoted_id = f"SW_{slug or 'OBJ'}_{row_hash[:8]}"
            conn.execute(
                """
                INSERT OR REPLACE INTO transient_candidates (
                    object_id, broker, ra_deg, dec_deg, healpix_n9, ndet,
                    first_mjd, last_mjd, mean_mag, deltamag,
                    in_ground_blind_spot, anomaly_score, cerberus_triage, ingested_utc
                ) VALUES (?, ?, ?, ?, ?, 1, NULL, NULL, NULL, 0.0, 0, 2.5, 'SKYWATCH_INGEST', ?)
                """,
                (promoted_id, f"SkyWatch:{source_sheet}", ra_deg, dec_deg, hpx9, now_utc),
            )
            existing_coords.append((promoted_id, ra_deg, dec_deg))
            stats["promoted"] += 1
            final_status = clean_status

        conn.execute(
            """
            INSERT OR REPLACE INTO skywatch_sheet_log (
                row_hash, source_sheet, raw_timestamp, signal_type,
                target_label, ra_deg, dec_deg, healpix_n9,
                clean_status, promoted_object_id, processed_utc
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row_hash,
                source_sheet,
                raw_ts,
                sig_type,
                target_label,
                round(ra_deg, 6),
                round(dec_deg, 6),
                hpx9,
                final_status,
                promoted_id,
                now_utc,
            ),
        )

    conn.commit()
    return stats


def pull_sheet_via_exec(exec_url: str = SKYWATCH_EXEC_URL) -> list[list[str]]:
    sep = "&" if "?" in exec_url else "?"
    url = f"{exec_url}{sep}action=pull_skywatch"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "WOLF-SkyWatch-Bridge/1.1", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw_body = resp.read().decode("utf-8", errors="replace").strip()
    if not raw_body or raw_body.startswith("<"):
        print("[WARN] Remote /exec returned non-JSON payload (check Apps Script action=pull_skywatch).")
        return []
    payload = json.loads(raw_body)
    if isinstance(payload, list):
        return payload
    return payload.get("rows", [])


def push_fused_targets_to_drone4(
    conn: sqlite3.Connection,
    exec_url: str = SKYWATCH_EXEC_URL,
    min_priority: float = 3.0,
    limit: int = 25,
) -> int:
    table_exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='fused_sky_targets'"
    ).fetchone()
    if not table_exists:
        return 0

    rows = conn.execute(
        """
        SELECT object_id, broker, ra_deg, dec_deg, healpix_n9,
               fused_priority, classification, spherex_status, rubin_status,
               closest_sep_arcsec
        FROM fused_sky_targets
        WHERE fused_priority >= ?
        ORDER BY fused_priority DESC
        LIMIT ?
        """,
        (min_priority, limit),
    ).fetchall()

    if not rows:
        return 0

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    formatted_rows: list[dict[str, str]] = []
    for (
        oid,
        broker,
        ra,
        dec,
        hpx9,
        prio,
        cls_tag,
        sp_st,
        rb_st,
        sep_arcsec,
    ) in rows:
        sys_status = "AMBER" if cls_tag in ("ORPHAN_HOSTLESS", "IR_EXCESS_CANDIDATE") else "GREEN"
        payload_summary = (
            f"{oid} [{cls_tag}] Prio={prio:.2f} RA={ra:.5f} Dec={dec:.5f} "
            f"HPX9={hpx9} SPHEREx={sp_st} Rubin={rb_st}"
            + (f" Sep={sep_arcsec:.2f}\"" if sep_arcsec is not None else "")
        )
        formatted_rows.append(
            {
                "COMMAND_SIGNAL": "SKY_SIGNAL",
                "TIMESTAMP_LOG": now_str,
                "ORIGIN_ID": NODE_ORIGIN_ID,
                "DATA_PAYLOAD": payload_summary,
                "SYSTEM_STATUS": sys_status,
                "GPS_COORDINATES": f"ICRS:{ra:.6f},{dec:.6f}",
                "IMAGE_ASSET_ID": "",
                "CONTACT_INTEL": str(broker),
                "RESOURCE_TAGS": f"SKYWATCH,{cls_tag},HPX9_{hpx9}",
                "FLEX_VAULT": exec_url,
            }
        )

    body = json.dumps(
        {
            "action": "ingest_drone4_batch",
            "columns": DRONE4_COLUMNS,
            "rows": formatted_rows,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        exec_url,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "WOLF-SkyWatch-Bridge/1.1"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        resp.read()

    return len(formatted_rows)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="W.O.L.F. SkyWatch / SkySheets Cleaner & Drone_4 Bridge"
    )
    parser.add_argument("--db", default=DB_PATH, help="SQLite WAL database path.")
    parser.add_argument("--csv", default="", help="Optional local CSV export to clean.")
    parser.add_argument("--source-name", default="Drone_4_SkyWatch", help="Logical sheet tag.")
    parser.add_argument("--pull-remote", action="store_true", help="Pull raw rows from /exec.")
    parser.add_argument("--push-drone4", action="store_true", help="Push fused targets to Drone_4.")
    parser.add_argument("--min-priority", type=float, default=3.0, help="Min priority to push.")
    args = parser.parse_args()

    backend = "astropy" if HAS_ASTROPY else "stdlib-spherical"
    print(f"[INFO] SkyWatch Bridge initialized (geometry backend={backend}).")

    conn = init_bridge_db(args.db)
    try:
        raw_rows: list[list[str]] = []
        if args.csv:
            with open(args.csv, "r", encoding="utf-8", errors="replace") as fh:
                raw_rows.extend(list(csv.reader(fh)))
        if args.pull_remote:
            raw_rows.extend(pull_sheet_via_exec())

        if raw_rows:
            stats = clean_and_ingest_rows(
                conn=conn, rows=raw_rows, source_sheet=args.source_name
            )
            print(
                f"SkyWatch Clean Complete ({args.source_name}): "
                f"total={stats['total']}, promoted={stats['promoted']}, "
                f"deduped={stats['deduped']}, rejected={stats['rejected']}"
            )
        elif args.pull_remote:
            print("SkyWatch Pull Complete: 0 remote rows returned.")

        if args.push_drone4:
            pushed = push_fused_targets_to_drone4(
                conn=conn, min_priority=args.min_priority
            )
            print(f"Pushed {pushed} enriched targets to Drone_4 schema.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
