# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
#!/usr/bin/env python3
"""
W.O.L.F. Sky Sentinel — IRSA TAP (SPHEREx DR1) & Rubin PPDB Cross-Matcher + Target Fusion
Uses astropy.coordinates.SkyCoord when installed and falls back automatically to exact
Vincenty spherical separation in pure Python when invoked from bare Termux python3.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import re
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

try:
    import astropy.units as u
    from astropy.coordinates import SkyCoord

    HAS_ASTROPY = True
except ModuleNotFoundError:
    HAS_ASTROPY = False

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

IRSA_TAP_SYNC_URL = os.getenv(
    "IRSA_TAP_SYNC_URL",
    "https://irsa.ipac.caltech.edu/TAP/sync",
)
SPHEREX_DR1_TABLE = os.getenv("SPHEREX_DR1_TABLE", "spherex.obscore")
SPHEREX_RA_COL = os.getenv("SPHEREX_RA_COL", "s_ra")
SPHEREX_DEC_COL = os.getenv("SPHEREX_DEC_COL", "s_dec")

RUBIN_TAP_SYNC_URL = os.getenv(
    "RUBIN_TAP_SYNC_URL",
    "https://data.lsst.cloud/api/tap/sync",
)
RUBIN_PPDB_TABLE = os.getenv("RUBIN_PPDB_TABLE", "dp1.DiaObject")
RUBIN_RA_COL = os.getenv("RUBIN_RA_COL", "ra")
RUBIN_DEC_COL = os.getenv("RUBIN_DEC_COL", "dec")
RUBIN_TAP_TOKEN = os.getenv("RUBIN_TAP_TOKEN", "").strip()

MATCH_RADIUS_ARCSEC = float(os.getenv("WOLF_MATCH_RADIUS_ARCSEC", "3.0"))
MIN_ANOMALY_SCORE = float(os.getenv("WOLF_MIN_ANOMALY_SCORE", "0.0"))
REQUEST_TIMEOUT_SEC = int(os.getenv("WOLF_TAP_TIMEOUT_SEC", "25"))
REQUEST_DELAY_SEC = float(os.getenv("WOLF_TAP_DELAY_SEC", "0.40"))
MAX_RETRIES = int(os.getenv("WOLF_TAP_MAX_RETRIES", "2"))
MAX_CONE_ROWS = int(os.getenv("WOLF_TAP_MAX_CONE_ROWS", "10"))

_SAFE_IDENT_RE = re.compile(r'^[A-Za-z0-9_."]+$')
_RETRYABLE_HTTP_CODES = {429, 500, 502, 503, 504}


class TapResponseError(RuntimeError):
    """Raised when a TAP server returns a non-CSV or error payload."""


def _validate_identifier(name: str, label: str) -> str:
    cleaned = name.strip()
    if not cleaned or not _SAFE_IDENT_RE.match(cleaned):
        raise ValueError(f"Unsafe ADQL {label} identifier: {name!r}")
    return cleaned


def compute_separations_arcsec(
    cand_ra_deg: float,
    cand_dec_deg: float,
    cat_ras: list[float],
    cat_decs: list[float],
) -> list[float]:
    if HAS_ASTROPY:
        c1 = SkyCoord(ra=cand_ra_deg * u.deg, dec=cand_dec_deg * u.deg, frame="icrs")
        c2 = SkyCoord(ra=cat_ras * u.deg, dec=cat_decs * u.deg, frame="icrs")
        return [float(x) for x in c1.separation(c2).arcsec]

    a1 = math.radians(cand_ra_deg)
    d1 = math.radians(cand_dec_deg)
    sin_d1, cos_d1 = math.sin(d1), math.cos(d1)
    out: list[float] = []
    for r_deg, d_deg in zip(cat_ras, cat_decs):
        a2 = math.radians(r_deg)
        d2 = math.radians(d_deg)
        da = a2 - a1
        sin_d2, cos_d2 = math.sin(d2), math.cos(d2)
        sin_da, cos_da = math.sin(da), math.cos(da)
        y = math.hypot(cos_d2 * sin_da, cos_d1 * sin_d2 - sin_d1 * cos_d2 * cos_da)
        x = sin_d1 * sin_d2 + cos_d1 * cos_d2 * cos_da
        out.append(math.degrees(math.atan2(y, x)) * 3600.0)
    return out


def init_crossmatch_db(db_path: str = DB_PATH) -> sqlite3.Connection:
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
        CREATE TABLE IF NOT EXISTS catalog_crossmatches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            object_id TEXT NOT NULL,
            catalog_tag TEXT NOT NULL,
            tap_table TEXT NOT NULL,
            status TEXT NOT NULL,
            match_count INTEGER NOT NULL,
            is_truncated INTEGER NOT NULL DEFAULT 0,
            min_sep_arcsec REAL,
            matched_ra_deg REAL,
            matched_dec_deg REAL,
            raw_sample_json TEXT,
            matched_utc TEXT NOT NULL,
            UNIQUE(object_id, catalog_tag, tap_table)
        );
        """
    )
    existing_cols = {
        row[1] for row in conn.execute("PRAGMA table_info(catalog_crossmatches);")
    }
    if "is_truncated" not in existing_cols:
        conn.execute(
            "ALTER TABLE catalog_crossmatches ADD COLUMN is_truncated INTEGER NOT NULL DEFAULT 0;"
        )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS fused_sky_targets (
            object_id TEXT PRIMARY KEY,
            broker TEXT NOT NULL,
            ra_deg REAL NOT NULL,
            dec_deg REAL NOT NULL,
            healpix_n9 INTEGER NOT NULL,
            base_anomaly_score REAL NOT NULL,
            fused_priority REAL NOT NULL,
            classification TEXT NOT NULL,
            spherex_status TEXT,
            rubin_status TEXT,
            closest_sep_arcsec REAL,
            updated_utc TEXT NOT NULL
        );
        """
    )
    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_crossmatch_object
        ON catalog_crossmatches (object_id, catalog_tag);
        """
    )
    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_fused_priority
        ON fused_sky_targets (fused_priority DESC);
        """
    )
    conn.commit()
    return conn


def load_candidates(
    conn: sqlite3.Connection,
    min_score: float = MIN_ANOMALY_SCORE,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    sql = """
        SELECT object_id, broker, ra_deg, dec_deg, healpix_n9,
               anomaly_score, deltamag, in_ground_blind_spot
        FROM transient_candidates
        WHERE anomaly_score >= ?
        ORDER BY anomaly_score DESC, last_mjd DESC
    """
    params: list[Any] = [min_score]
    if limit is not None and limit > 0:
        sql += " LIMIT ?"
        params.append(limit)

    rows = conn.execute(sql, params).fetchall()
    return [
        {
            "object_id": str(r[0]),
            "broker": str(r[1]),
            "ra_deg": float(r[2]),
            "dec_deg": float(r[3]),
            "healpix_n9": int(r[4]),
            "anomaly_score": float(r[5]),
            "deltamag": float(r[6] or 0.0),
            "in_ground_blind_spot": int(r[7] or 0),
        }
        for r in rows
    ]


def _load_completed_keys(conn: sqlite3.Connection) -> set[tuple[str, str, str]]:
    rows = conn.execute(
        """
        SELECT object_id, catalog_tag, tap_table
        FROM catalog_crossmatches
        WHERE status IN ('MATCHED', 'NO_MATCH')
        """
    ).fetchall()
    return {(str(r[0]), str(r[1]), str(r[2])) for r in rows}


def _retry_delay(exc: urllib.error.HTTPError, attempt: int) -> float:
    retry_after = exc.headers.get("Retry-After") if exc.headers else None
    if retry_after:
        try:
            return min(max(float(retry_after), 0.5), 60.0)
        except ValueError:
            pass
    return 1.5 * (2**attempt)


def _post_tap_adql(
    tap_url: str,
    adql: str,
    bearer_token: str = "",
    timeout: int = REQUEST_TIMEOUT_SEC,
    maxrec: int = MAX_CONE_ROWS,
    max_retries: int = MAX_RETRIES,
) -> list[dict[str, str]]:
    payload = urllib.parse.urlencode(
        {
            "REQUEST": "doQuery",
            "LANG": "ADQL",
            "FORMAT": "CSV",
            "MAXREC": str(maxrec),
            "QUERY": adql,
        }
    ).encode("utf-8")

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "text/csv, text/plain",
        "User-Agent": "WOLF-Sky-Sentinel-CrossMatch/1.3",
    }
    if bearer_token:
        headers["Authorization"] = f"Bearer {bearer_token}"

    last_exc: Exception | None = None
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(
            tap_url, data=payload, headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body_text = resp.read().decode("utf-8", errors="replace")
                stripped = body_text.lstrip()
                if not stripped:
                    return []
                if stripped.startswith("<"):
                    snippet = re.sub(r"\s+", " ", stripped)[:300]
                    raise TapResponseError(f"Non-CSV TAP payload: {snippet}")
                reader = csv.DictReader(io.StringIO(body_text))
                return [
                    {k.strip(): (v or "").strip() for k, v in row.items() if k}
                    for row in reader
                ]
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in _RETRYABLE_HTTP_CODES and attempt < max_retries:
                time.sleep(_retry_delay(exc, attempt))
                continue
            raise
        except urllib.error.URLError as exc:
            last_exc = exc
            if attempt < max_retries:
                time.sleep(1.5 * (2**attempt))
                continue
            raise

    assert last_exc is not None
    raise last_exc


def discover_irsa_spherex_tables(
    tap_url: str = IRSA_TAP_SYNC_URL,
    timeout: int = REQUEST_TIMEOUT_SEC,
) -> list[str]:
    adql = (
        "SELECT TOP 20 table_name FROM TAP_SCHEMA.tables "
        "WHERE LOWER(table_name) LIKE '%spherex%' "
        "OR LOWER(description) LIKE '%spherex%'"
    )
    rows = _post_tap_adql(tap_url=tap_url, adql=adql, timeout=timeout, maxrec=20)
    names: list[str] = []
    for r in rows:
        lower_map = {k.lower(): v for k, v in r.items()}
        tname = lower_map.get("table_name") or next(iter(r.values()), "")
        if tname and tname not in names:
            names.append(tname)
    return names


def _get_ci(row: dict[str, str], col_name: str) -> str:
    if col_name in row:
        return row[col_name]
    target = col_name.lower()
    for k, v in row.items():
        if k.lower() == target:
            return v
    return ""


def cone_match_candidate(
    tap_url: str,
    table_name: str,
    ra_col: str,
    dec_col: str,
    cand_ra_deg: float,
    cand_dec_deg: float,
    radius_arcsec: float = MATCH_RADIUS_ARCSEC,
    bearer_token: str = "",
    timeout: int = REQUEST_TIMEOUT_SEC,
    max_rows: int = MAX_CONE_ROWS,
) -> dict[str, Any]:
    safe_table = _validate_identifier(table_name, "table")
    safe_ra = _validate_identifier(ra_col, "ra_col")
    safe_dec = _validate_identifier(dec_col, "dec_col")
    radius_deg = max(radius_arcsec, 0.1) / 3600.0

    adql = (
        f"SELECT TOP {int(max_rows)} * FROM {safe_table} "
        f"WHERE 1 = CONTAINS("
        f"POINT('ICRS', {safe_ra}, {safe_dec}), "
        f"CIRCLE('ICRS', {cand_ra_deg:.8f}, {cand_dec_deg:.8f}, {radius_deg:.8f}))"
    )

    rows = _post_tap_adql(
        tap_url=tap_url,
        adql=adql,
        bearer_token=bearer_token,
        timeout=timeout,
        maxrec=max_rows,
    )
    if not rows:
        return {
            "status": "NO_MATCH",
            "match_count": 0,
            "is_truncated": 0,
            "min_sep_arcsec": None,
            "matched_ra_deg": None,
            "matched_dec_deg": None,
            "raw_sample": [],
        }

    is_truncated = 1 if len(rows) >= max_rows else 0
    cat_ras: list[float] = []
    cat_decs: list[float] = []
    valid_rows: list[dict[str, str]] = []

    for row in rows:
        try:
            r_val = float(_get_ci(row, safe_ra))
            d_val = float(_get_ci(row, safe_dec))
        except (TypeError, ValueError):
            continue
        if not (
            math.isfinite(r_val)
            and math.isfinite(d_val)
            and -90.0 <= d_val <= 90.0
        ):
            continue
        cat_ras.append(r_val)
        cat_decs.append(d_val)
        valid_rows.append(row)

    if not valid_rows:
        return {
            "status": "PARSE_ERR",
            "match_count": 0,
            "is_truncated": is_truncated,
            "min_sep_arcsec": None,
            "matched_ra_deg": None,
            "matched_dec_deg": None,
            "raw_sample": rows[:2],
        }

    seps_arcsec = compute_separations_arcsec(
        cand_ra_deg, cand_dec_deg, cat_ras, cat_decs
    )
    order = sorted(range(len(seps_arcsec)), key=lambda i: seps_arcsec[i])
    best_idx = order[0]
    sorted_sample = [valid_rows[i] for i in order[:3]]

    return {
        "status": "MATCHED",
        "match_count": len(valid_rows),
        "is_truncated": is_truncated,
        "min_sep_arcsec": round(float(seps_arcsec[best_idx]), 4),
        "matched_ra_deg": round(float(cat_ras[best_idx]), 6),
        "matched_dec_deg": round(float(cat_decs[best_idx]), 6),
        "raw_sample": sorted_sample,
    }


def refresh_fused_priorities(conn: sqlite3.Connection) -> int:
    now_utc = datetime.now(timezone.utc).isoformat()
    cands = conn.execute(
        """
        SELECT object_id, broker, ra_deg, dec_deg, healpix_n9,
               anomaly_score, deltamag
        FROM transient_candidates
        """
    ).fetchall()

    xmatch_rows = conn.execute(
        """
        SELECT object_id, catalog_tag, status, min_sep_arcsec
        FROM catalog_crossmatches
        """
    ).fetchall()

    by_obj: dict[str, dict[str, tuple[str, float | None]]] = {}
    for oid, cat_tag, status, sep in xmatch_rows:
        by_obj.setdefault(str(oid), {})[str(cat_tag)] = (
            str(status),
            float(sep) if sep is not None else None,
        )

    updated = 0
    for oid, broker, ra, dec, hpx9, base_score, deltamag in cands:
        oid_str = str(oid)
        base = float(base_score)
        dmag = float(deltamag or 0.0)
        cats = by_obj.get(oid_str, {})

        sp_status, sp_sep = cats.get("SPHEREx_DR1", ("UNQUERIED", None))
        rb_status, rb_sep = cats.get("RUBIN_PPDB", ("UNQUERIED", None))

        seps = [s for s in (sp_sep, rb_sep) if s is not None]
        closest_sep = min(seps) if seps else None

        if sp_status == "NO_MATCH" and rb_status in ("NO_MATCH", "SKIPPED_NO_TOKEN"):
            classification = "ORPHAN_HOSTLESS"
            delta_score = 2.5
        elif sp_status == "MATCHED" and rb_status in ("NO_MATCH", "SKIPPED_NO_TOKEN"):
            classification = "IR_EXCESS_CANDIDATE"
            delta_score = 2.0
        elif rb_status == "MATCHED" and rb_sep is not None and rb_sep < 0.5:
            if dmag >= 2.0:
                classification = "OUTBURST_ON_KNOWN_SOURCE"
                delta_score = 1.0
            else:
                classification = "KNOWN_DIA_VARIABLE"
                delta_score = -1.5
        else:
            classification = "PENDING_OR_UNRESOLVED"
            delta_score = 0.0

        fused = round(max(base + delta_score, 0.0), 4)
        conn.execute(
            """
            INSERT INTO fused_sky_targets (
                object_id, broker, ra_deg, dec_deg, healpix_n9,
                base_anomaly_score, fused_priority, classification,
                spherex_status, rubin_status, closest_sep_arcsec, updated_utc
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(object_id) DO UPDATE SET
                base_anomaly_score = excluded.base_anomaly_score,
                fused_priority = excluded.fused_priority,
                classification = excluded.classification,
                spherex_status = excluded.spherex_status,
                rubin_status = excluded.rubin_status,
                closest_sep_arcsec = excluded.closest_sep_arcsec,
                updated_utc = excluded.updated_utc
            """,
            (
                oid_str,
                str(broker),
                float(ra),
                float(dec),
                int(hpx9),
                base,
                fused,
                classification,
                sp_status,
                rb_status,
                closest_sep,
                now_utc,
            ),
        )
        updated += 1

    conn.commit()
    return updated


def run_crossmatch(
    db_path: str = DB_PATH,
    spherex_table: str = SPHEREX_DR1_TABLE,
    rubin_table: str = RUBIN_PPDB_TABLE,
    radius_arcsec: float = MATCH_RADIUS_ARCSEC,
    min_score: float = MIN_ANOMALY_SCORE,
    limit: int | None = None,
    skip_completed: bool = True,
) -> list[dict[str, Any]]:
    conn = init_crossmatch_db(db_path=db_path)
    summaries: list[dict[str, Any]] = []
    targets = [
        (
            "SPHEREx_DR1",
            IRSA_TAP_SYNC_URL,
            spherex_table,
            SPHEREX_RA_COL,
            SPHEREX_DEC_COL,
            "",
        ),
        (
            "RUBIN_PPDB",
            os.getenv("PUBLIC_FALLBACK_TAP_URL", "https://irsa.ipac.caltech.edu/TAP/sync") if (not RUBIN_TAP_TOKEN and "lsst.cloud" in RUBIN_TAP_SYNC_URL.lower()) else RUBIN_TAP_SYNC_URL,
            os.getenv("PUBLIC_FALLBACK_TABLE", "allwise_p3as_psd") if (not RUBIN_TAP_TOKEN and "lsst.cloud" in RUBIN_TAP_SYNC_URL.lower()) else rubin_table,
            os.getenv("PUBLIC_FALLBACK_RA_COL", "ra") if (not RUBIN_TAP_TOKEN and "lsst.cloud" in RUBIN_TAP_SYNC_URL.lower()) else RUBIN_RA_COL,
            os.getenv("PUBLIC_FALLBACK_DEC_COL", "dec") if (not RUBIN_TAP_TOKEN and "lsst.cloud" in RUBIN_TAP_SYNC_URL.lower()) else RUBIN_DEC_COL,
            RUBIN_TAP_TOKEN,
        ),
    ]

    try:
        candidates = load_candidates(conn=conn, min_score=min_score, limit=limit)
        completed = _load_completed_keys(conn) if skip_completed else set()

        total_cands = len(candidates)
        for idx, cand in enumerate(candidates, start=1):
            for catalog_tag, tap_url, tbl, ra_col, dec_col, token in targets:
                if (cand["object_id"], catalog_tag, tbl) in completed:
                    continue

                matched_utc = datetime.now(timezone.utc).isoformat()
                is_truncated = 0

                if not token and "lsst.cloud" in tap_url.lower():
                    status = "SKIPPED_NO_TOKEN"
                    match_count = 0
                    min_sep = None
                    m_ra = None
                    m_dec = None
                    sample_json = json.dumps(
                        {"note": "Set RUBIN_TAP_TOKEN to query data.lsst.cloud"},
                        separators=(",", ":"),
                    )
                else:
                    try:
                        res = cone_match_candidate(
                            tap_url=tap_url,
                            table_name=tbl,
                            ra_col=ra_col,
                            dec_col=dec_col,
                            cand_ra_deg=cand["ra_deg"],
                            cand_dec_deg=cand["dec_deg"],
                            radius_arcsec=radius_arcsec,
                            bearer_token=token,
                        )
                        status = res["status"]
                        match_count = int(res["match_count"])
                        is_truncated = int(res.get("is_truncated", 0))
                        min_sep = res["min_sep_arcsec"]
                        m_ra = res["matched_ra_deg"]
                        m_dec = res["matched_dec_deg"]
                        sample_json = json.dumps(
                            res["raw_sample"], separators=(",", ":")
                        )
                    except urllib.error.HTTPError as exc:
                        err_body = ""
                        try:
                            err_body = exc.read().decode("utf-8", errors="replace")[:400]
                        except Exception:
                            pass
                        status = f"HTTP_{exc.code}"
                        match_count = 0
                        min_sep = None
                        m_ra = None
                        m_dec = None
                        sample_json = json.dumps(
                            {"error": str(exc.reason), "body": err_body},
                            separators=(",", ":"),
                        )
                    except Exception as exc:
                        status = "QUERY_ERR"
                        match_count = 0
                        min_sep = None
                        m_ra = None
                        m_dec = None
                        sample_json = json.dumps(
                            {"error": f"{type(exc).__name__}: {exc}"},
                            separators=(",", ":"),
                        )

                conn.execute(
                    """
                    INSERT INTO catalog_crossmatches (
                        object_id, catalog_tag, tap_table, status, match_count,
                        is_truncated, min_sep_arcsec, matched_ra_deg,
                        matched_dec_deg, raw_sample_json, matched_utc
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(object_id, catalog_tag, tap_table) DO UPDATE SET
                        status = excluded.status,
                        match_count = excluded.match_count,
                        is_truncated = excluded.is_truncated,
                        min_sep_arcsec = excluded.min_sep_arcsec,
                        matched_ra_deg = excluded.matched_ra_deg,
                        matched_dec_deg = excluded.matched_dec_deg,
                        raw_sample_json = excluded.raw_sample_json,
                        matched_utc = excluded.matched_utc
                    """,
                    (
                        cand["object_id"],
                        catalog_tag,
                        tbl,
                        status,
                        match_count,
                        is_truncated,
                        min_sep,
                        m_ra,
                        m_dec,
                        sample_json,
                        matched_utc,
                    ),
                )
                conn.commit()
                summaries.append(
                    {
                        "object_id": cand["object_id"],
                        "catalog_tag": catalog_tag,
                        "status": status,
                        "match_count": match_count,
                        "is_truncated": is_truncated,
                        "min_sep_arcsec": min_sep,
                    }
                )
                print(
                    f"[{idx}/{total_cands}] {cand['object_id']} -> {catalog_tag}: "
                    f"{status} (n={match_count}, sep={min_sep})",
                    flush=True,
                )
                if status != "SKIPPED_NO_TOKEN" and REQUEST_DELAY_SEC > 0:
                    time.sleep(REQUEST_DELAY_SEC)

        refresh_fused_priorities(conn)
    finally:
        conn.close()

    return summaries


def main() -> None:
    parser = argparse.ArgumentParser(
        description="W.O.L.F. Sky Sentinel TAP Cross-Matcher"
    )
    parser.add_argument(
        "--discover-irsa",
        action="store_true",
        help="List SPHEREx tables from IRSA TAP_SCHEMA.tables and exit.",
    )
    parser.add_argument("--db", default=DB_PATH, help="SQLite DB path.")
    parser.add_argument(
        "--radius",
        type=float,
        default=MATCH_RADIUS_ARCSEC,
        help="Cone search radius in arcseconds.",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=MIN_ANOMALY_SCORE,
        help="Minimum anomaly_score filter.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of candidates to query.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-query candidates even if already MATCHED or NO_MATCH.",
    )
    args = parser.parse_args()

    if args.discover_irsa:
        for name in discover_irsa_spherex_tables():
            print(name)
        return

    results = run_crossmatch(
        db_path=args.db,
        radius_arcsec=args.radius,
        min_score=args.min_score,
        limit=args.limit,
        skip_completed=not args.force,
    )
    matched = [r for r in results if r["status"] == "MATCHED"]
    skipped = [r for r in results if r["status"] == "SKIPPED_NO_TOKEN"]
    errors = [
        r
        for r in results
        if r["status"] not in ("MATCHED", "NO_MATCH", "SKIPPED_NO_TOKEN")
    ]
    print(
        f"Completed {len(results)} TAP checks "
        f"({len(matched)} matched, {len(skipped)} skipped-token, "
        f"{len(errors)} errors within {args.radius}\")."
    )
    for item in matched[:15]:
        trunc_flag = " [TRUNC]" if item["is_truncated"] else ""
        print(
            f"  [MATCH] {item['object_id']} -> {item['catalog_tag']} "
            f"(n={item['match_count']}{trunc_flag}, sep={item['min_sep_arcsec']}\")"
        )


if __name__ == "__main__":
    main()
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
