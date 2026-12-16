#!/usr/bin/env python3
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
W.O.L.F. Sky Sentinel - Navigable 3D Star Atlas & Personal Sightings Ledger
Builds a local SQLite WAL + HLC celestial database with:
  - True 3D Cartesian coordinates (X, Y, Z in light-years, Sol-centered)
  - 3D proper-motion + radial-velocity vectors for epoch propagation
  - Millisecond Pulsar XNAV triangulation beacons
  - Recorded personal sightings, custom waypoints, and Cerberus anomaly pins
  - Compact JSON export for Three.js dual-mode (Observatory Dome / Helmsman 3D)
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import os
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "star_atlas.db"
CACHE_DIR = BASE_DIR / ".cache"
EXPORT_JSON = BASE_DIR / "atlas_nav.json"

HYG_MIRRORS = [
    "https://raw.githubusercontent.com/astronexus/HYG-Database/master/hyg/v3/hyg_v38.csv.gz",
    "https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv.gz",
    "https://astronexus.com/downloads/hygdata_v41.csv.gz",
]

PARSEC_TO_LY = 3.261563777167433
KM_S_TO_LY_YR = 1.0227121650537077e-6
MAS_YR_TO_RAD_YR = 4.84813681109536e-9

# Real Millisecond & Navigation Pulsars (J2000 RA deg, Dec deg, Dist ly, Period ms, Name)
XNAV_PULSARS = [
    ("PSR B0531+21 (Crab)", 83.63308, 22.01450, 6523.0, 33.3924123, "Supernova remnant optical/X-ray timing beacon"),
    ("PSR B0833-45 (Vela)", 128.83588, -45.17643, 936.0, 89.3283850, "Southern hemisphere gamma/X-ray pulsar beacon"),
    ("PSR B1937+21", 294.91067, 21.58309, 11740.0, 1.5578065, "First discovered millisecond pulsar; ultra-stable clock"),
    ("PSR J0437-4715", 69.31618, -47.25251, 509.8, 5.7574519, "Closest and brightest millisecond pulsar to Sol"),
    ("PSR B1821-24", 276.13337, -24.86978, 17900.0, 3.0543149, "M28 globular cluster high-luminosity X-ray pulsar"),
    ("PSR J0218+4232", 34.52646, 42.53817, 10270.0, 2.3230905, "Northern sky XNAV navigation reference beacon"),
    ("PSR B1509-58", 228.48179, -59.13578, 14350.0, 150.658414, "High-energy X-ray timing pulsar in Circinus"),
]


class HybridLogicalClock:
    def __init__(self, node_id: str = "WOLF-ATLAS"):
        self.node_id = node_id
        self.last_wall_ms = 0
        self.counter = 0

    def tick(self) -> str:
        now_ms = int(time.time() * 1000)
        if now_ms > self.last_wall_ms:
            self.last_wall_ms = now_ms
            self.counter = 0
        else:
            self.counter += 1
        return f"{self.last_wall_ms:013d}-{self.counter:04d}-{self.node_id}"


def connect_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA temp_store=MEMORY;")
    conn.execute("PRAGMA cache_size=-32000;")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS stars_catalog (
            star_id INTEGER PRIMARY KEY,
            hip INTEGER,
            hd INTEGER,
            proper_name TEXT,
            bayer_flamsteed TEXT,
            con TEXT,
            ra_deg REAL NOT NULL,
            dec_deg REAL NOT NULL,
            dist_ly REAL NOT NULL,
            mag REAL NOT NULL,
            abs_mag REAL,
            ci REAL,
            spect TEXT,
            x_ly REAL NOT NULL,
            y_ly REAL NOT NULL,
            z_ly REAL NOT NULL,
            vx_ly_yr REAL DEFAULT 0.0,
            vy_ly_yr REAL DEFAULT 0.0,
            vz_ly_yr REAL DEFAULT 0.0,
            is_pulsar INTEGER DEFAULT 0,
            pulsar_period_ms REAL,
            notes TEXT,
            hlc TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_stars_mag ON stars_catalog(mag);
        CREATE INDEX IF NOT EXISTS idx_stars_dist ON stars_catalog(dist_ly);
        CREATE INDEX IF NOT EXISTS idx_stars_xyz ON stars_catalog(x_ly, y_ly, z_ly);
        CREATE INDEX IF NOT EXISTS idx_stars_proper ON stars_catalog(proper_name);

        CREATE TABLE IF NOT EXISTS sky_recordings (
            rec_id INTEGER PRIMARY KEY AUTOINCREMENT,
            hlc TEXT NOT NULL UNIQUE,
            recorded_utc TEXT NOT NULL,
            observer_lat REAL,
            observer_lon REAL,
            target_name TEXT NOT NULL,
            category TEXT NOT NULL,
            ra_deg REAL NOT NULL,
            dec_deg REAL NOT NULL,
            dist_ly REAL DEFAULT 0.0,
            x_ly REAL NOT NULL,
            y_ly REAL NOT NULL,
            z_ly REAL NOT NULL,
            mag REAL,
            notes TEXT,
            sha256_seal TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_rec_utc ON sky_recordings(recorded_utc);
        CREATE INDEX IF NOT EXISTS idx_rec_cat ON sky_recordings(category);

        CREATE TABLE IF NOT EXISTS nav_waypoints (
            wp_id INTEGER PRIMARY KEY AUTOINCREMENT,
            hlc TEXT NOT NULL UNIQUE,
            label TEXT NOT NULL UNIQUE,
            wp_type TEXT NOT NULL,
            ra_deg REAL NOT NULL,
            dec_deg REAL NOT NULL,
            dist_ly REAL NOT NULL,
            x_ly REAL NOT NULL,
            y_ly REAL NOT NULL,
            z_ly REAL NOT NULL,
            color_hex TEXT DEFAULT '#479c74',
            dedication TEXT
        );
        """
    )
    conn.commit()


def spherical_to_cartesian(ra_deg: float, dec_deg: float, dist_ly: float) -> tuple[float, float, float]:
    ra = math.radians(ra_deg)
    dec = math.radians(dec_deg)
    cos_dec = math.cos(dec)
    x = dist_ly * cos_dec * math.cos(ra)
    y = dist_ly * cos_dec * math.sin(ra)
    z = dist_ly * math.sin(dec)
    return x, y, z


def compute_3d_velocity(
    ra_deg: float,
    dec_deg: float,
    dist_ly: float,
    pm_ra_mas_yr: float,
    pm_dec_mas_yr: float,
    rv_km_s: float,
) -> tuple[float, float, float]:
    ra = math.radians(ra_deg)
    dec = math.radians(dec_deg)
    sin_ra, cos_ra = math.sin(ra), math.cos(ra)
    sin_dec, cos_dec = math.sin(dec), math.cos(dec)

    v_rad = rv_km_s * KM_S_TO_LY_YR
    v_ra = dist_ly * (pm_ra_mas_yr * MAS_YR_TO_RAD_YR)
    v_dec = dist_ly * (pm_dec_mas_yr * MAS_YR_TO_RAD_YR)

    vx = v_rad * cos_dec * cos_ra - v_ra * sin_ra - v_dec * sin_dec * cos_ra
    vy = v_rad * cos_dec * sin_ra + v_ra * cos_ra - v_dec * sin_dec * sin_ra
    vz = v_rad * sin_dec + v_dec * cos_dec
    return vx, vy, vz


def fetch_hyg_csv() -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached_csv = CACHE_DIR / "hyg_catalog.csv"
    if cached_csv.exists() and cached_csv.stat().st_size > 1_000_000:
        return cached_csv

    last_err = None
    for url in HYG_MIRRORS:
        try:
            print(f"[ATLAS] Fetching stellar catalog from {url} ...")
            req = urllib.request.Request(url, headers={"User-Agent": "WOLF-Sky-Sentinel/2.0"})
            with urllib.request.urlopen(req, timeout=45) as resp:
                raw = resp.read()
            text = gzip.decompress(raw).decode("utf-8", errors="replace")
            cached_csv.write_text(text, encoding="utf-8")
            print(f"[ATLAS] Cached {cached_csv.stat().st_size / 1_048_576:.2f} MB to {cached_csv}")
            return cached_csv
        except Exception as exc:
            last_err = exc
            print(f"[ATLAS] Mirror failed ({url}): {exc}", file=sys.stderr)

    raise RuntimeError(f"Unable to fetch HYG star catalog from any mirror: {last_err}")


def safe_float(val: str, default: float = 0.0) -> float:
    if val is None or val == "":
        return default
    try:
        f = float(val)
        return f if math.isfinite(f) else default
    except ValueError:
        return default


def safe_int(val: str) -> int | None:
    if val is None or val == "":
        return None
    try:
        return int(float(val))
    except ValueError:
        return None


def seed_catalog(conn: sqlite3.Connection, max_mag: float = 11.5) -> int:
    hlc = HybridLogicalClock("WOLF-SEED")
    csv_path = fetch_hyg_csv()
    rows_to_insert = []

    with csv_path.open("r", encoding="utf-8", errors="replace") as fh:
        reader = csv.DictReader(fh)
        for idx, row in enumerate(reader, start=1):
            mag = safe_float(row.get("mag"), 99.0)
            if mag > max_mag:
                continue

            ra_hours = safe_float(row.get("ra"), 0.0)
            ra_deg = (ra_hours * 15.0) % 360.0
            dec_deg = safe_float(row.get("dec"), 0.0)

            dist_pc = safe_float(row.get("dist"), 0.0)
            if dist_pc <= 0.0 or dist_pc >= 100000.0:
                dist_ly = 3261.56
            else:
                dist_ly = dist_pc * PARSEC_TO_LY

            proper = (row.get("proper") or "").strip()
            if idx == 1 and proper.lower() == "sol":
                dist_ly = 0.0

            x_ly, y_ly, z_ly = spherical_to_cartesian(ra_deg, dec_deg, dist_ly)
            pm_ra = safe_float(row.get("pmra"), 0.0)
            pm_dec = safe_float(row.get("pmdec"), 0.0)
            rv = safe_float(row.get("rv"), 0.0)
            vx, vy, vz = compute_3d_velocity(ra_deg, dec_deg, dist_ly, pm_ra, pm_dec, rv)

            bf = (row.get("bf") or "").strip()
            con = (row.get("con") or "").strip()
            spect = (row.get("spect") or "").strip()
            abs_mag = safe_float(row.get("absmag"), mag)
            ci = safe_float(row.get("ci"), 0.0)
            star_id = safe_int(row.get("id")) or idx
            hip = safe_int(row.get("hip"))
            hd = safe_int(row.get("hd"))

            rows_to_insert.append(
                (
                    star_id,
                    hip,
                    hd,
                    proper or None,
                    bf or None,
                    con or None,
                    ra_deg,
                    dec_deg,
                    dist_ly,
                    mag,
                    abs_mag,
                    ci,
                    spect or None,
                    x_ly,
                    y_ly,
                    z_ly,
                    vx,
                    vy,
                    vz,
                    0,
                    None,
                    None,
                    hlc.tick(),
                )
            )

    # Inject XNAV Millisecond Pulsar Navigation Beacons (IDs 9_000_001+)
    for p_idx, (name, ra_deg, dec_deg, dist_ly, period_ms, note) in enumerate(XNAV_PULSARS, start=9_000_001):
        x_ly, y_ly, z_ly = spherical_to_cartesian(ra_deg, dec_deg, dist_ly)
        rows_to_insert.append(
            (
                p_idx,
                None,
                None,
                name,
                "XNAV-BEACON",
                "XNAV",
                ra_deg,
                dec_deg,
                dist_ly,
                8.5,
                -2.0,
                -0.3,
                "PULSAR",
                x_ly,
                y_ly,
                z_ly,
                0.0,
                0.0,
                0.0,
                1,
                period_ms,
                note,
                hlc.tick(),
            )
        )

    conn.executemany(
        """
        INSERT OR REPLACE INTO stars_catalog (
            star_id, hip, hd, proper_name, bayer_flamsteed, con,
            ra_deg, dec_deg, dist_ly, mag, abs_mag, ci, spect,
            x_ly, y_ly, z_ly, vx_ly_yr, vy_ly_yr, vz_ly_yr,
            is_pulsar, pulsar_period_ms, notes, hlc
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows_to_insert,
    )
    conn.commit()
    return len(rows_to_insert)


def record_sighting(
    conn: sqlite3.Connection,
    target_name: str,
    category: str,
    ra_deg: float,
    dec_deg: float,
    dist_ly: float = 0.0,
    mag: float | None = None,
    notes: str = "",
    lat: float | None = None,
    lon: float | None = None,
) -> dict:
    hlc = HybridLogicalClock("WOLF-REC").tick()
    utc_now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    eff_dist = dist_ly if dist_ly > 0 else 1000.0
    x_ly, y_ly, z_ly = spherical_to_cartesian(ra_deg, dec_deg, eff_dist)

    payload = f"{hlc}|{utc_now}|{target_name}|{category}|{ra_deg:.6f}|{dec_deg:.6f}|{eff_dist:.4f}|{notes}|{SIGNATURE}"
    seal = hashlib.sha256(payload.encode("utf-8")).hexdigest()

    conn.execute(
        """
        INSERT INTO sky_recordings (
            hlc, recorded_utc, observer_lat, observer_lon, target_name,
            category, ra_deg, dec_deg, dist_ly, x_ly, y_ly, z_ly, mag, notes, sha256_seal
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (hlc, utc_now, lat, lon, target_name, category, ra_deg, dec_deg, eff_dist, x_ly, y_ly, z_ly, mag, notes, seal),
    )
    conn.commit()
    return {
        "hlc": hlc,
        "recorded_utc": utc_now,
        "target_name": target_name,
        "category": category,
        "ra_deg": ra_deg,
        "dec_deg": dec_deg,
        "xyz_ly": [round(x_ly, 4), round(y_ly, 4), round(z_ly, 4)],
        "sha256_seal": seal,
    }


def add_waypoint(
    conn: sqlite3.Connection,
    label: str,
    wp_type: str,
    ra_deg: float,
    dec_deg: float,
    dist_ly: float,
    color_hex: str = "#479c74",
    dedication: str = "",
) -> None:
    hlc = HybridLogicalClock("WOLF-WP").tick()
    x_ly, y_ly, z_ly = spherical_to_cartesian(ra_deg, dec_deg, dist_ly)
    conn.execute(
        """
        INSERT OR REPLACE INTO nav_waypoints (
            hlc, label, wp_type, ra_deg, dec_deg, dist_ly, x_ly, y_ly, z_ly, color_hex, dedication
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (hlc, label, wp_type, ra_deg, dec_deg, dist_ly, x_ly, y_ly, z_ly, color_hex, dedication),
    )
    conn.commit()


def plot_course(conn: sqlite3.Connection, origin_name: str, dest_name: str, year_offset: float = 0.0) -> dict:
    def lookup(name: str):
        cur = conn.execute(
            """
            SELECT proper_name, ra_deg, dec_deg, dist_ly, x_ly, y_ly, z_ly, vx_ly_yr, vy_ly_yr, vz_ly_yr
            FROM stars_catalog
            WHERE LOWER(proper_name) = LOWER(?) OR LOWER(bayer_flamsteed) = LOWER(?)
            LIMIT 1
            """,
            (name, name),
        )
        row = cur.fetchone()
        if not row:
            raise ValueError(f"Star or beacon not found in atlas: {name}")
        x = row["x_ly"] + row["vx_ly_yr"] * year_offset
        y = row["y_ly"] + row["vy_ly_yr"] * year_offset
        z = row["z_ly"] + row["vz_ly_yr"] * year_offset
        return dict(row), (x, y, z)

    o_row, (ox, oy, oz) = lookup(origin_name)
    d_row, (dx, dy, dz) = lookup(dest_name)

    vx, vy, vz = dx - ox, dy - oy, dz - oz
    dist_ly = math.sqrt(vx * vx + vy * vy + vz * vz)
    heading_ra = (math.degrees(math.atan2(vy, vx)) + 360.0) % 360.0
    heading_dec = math.degrees(math.asin(vz / dist_ly)) if dist_ly > 0 else 0.0

    return {
        "origin": o_row["proper_name"],
        "destination": d_row["proper_name"],
        "epoch_offset_years": year_offset,
        "distance_ly": round(dist_ly, 4),
        "distance_parsecs": round(dist_ly / PARSEC_TO_LY, 4),
        "vector_ly": [round(vx, 4), round(vy, 4), round(vz, 4)],
        "galactic_heading_deg": {"ra": round(heading_ra, 4), "dec": round(heading_dec, 4)},
    }


def export_webgl_atlas(conn: sqlite3.Connection, max_mag: float = 7.5, out_path: Path = EXPORT_JSON) -> dict:
    stars_cur = conn.execute(
        """
        SELECT star_id, proper_name, bayer_flamsteed, con, ra_deg, dec_deg, dist_ly,
               mag, ci, x_ly, y_ly, z_ly, vx_ly_yr, vy_ly_yr, vz_ly_yr, is_pulsar, pulsar_period_ms
        FROM stars_catalog
        WHERE mag <= ? OR is_pulsar = 1
        ORDER BY is_pulsar DESC, mag ASC
        """,
        (max_mag,),
    )
    stars = []
    for r in stars_cur.fetchall():
        stars.append(
            {
                "id": r["star_id"],
                "name": r["proper_name"] or r["bayer_flamsteed"] or f"HIP-{r['star_id']}",
                "con": r["con"],
                "ra": round(r["ra_deg"], 5),
                "dec": round(r["dec_deg"], 5),
                "d": round(r["dist_ly"], 3),
                "mag": round(r["mag"], 2),
                "ci": round(r["ci"] or 0.0, 2),
                "xyz": [round(r["x_ly"], 3), round(r["y_ly"], 3), round(r["z_ly"], 3)],
                "vel": [round(r["vx_ly_yr"], 7), round(r["vy_ly_yr"], 7), round(r["vz_ly_yr"], 7)],
                "pulsar": bool(r["is_pulsar"]),
                "period_ms": r["pulsar_period_ms"],
            }
        )

    rec_cur = conn.execute(
        """
        SELECT rec_id, hlc, recorded_utc, target_name, category, ra_deg, dec_deg,
               dist_ly, x_ly, y_ly, z_ly, mag, notes, sha256_seal
        FROM sky_recordings
        ORDER BY rec_id DESC
        LIMIT 500
        """
    )
    recordings = [dict(r) for r in rec_cur.fetchall()]

    wp_cur = conn.execute("SELECT * FROM nav_waypoints ORDER BY wp_id ASC")
    waypoints = [dict(r) for r in wp_cur.fetchall()]

    bundle = {
        "signature": SIGNATURE,
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "epoch": "J2000.0",
        "units": "light_years",
        "counts": {
            "stars_and_beacons": len(stars),
            "recordings": len(recordings),
            "waypoints": len(waypoints),
        },
        "stars": stars,
        "recordings": recordings,
        "waypoints": waypoints,
    }
    out_path.write_text(json.dumps(bundle, separators=(",", ":")), encoding="utf-8")
    return bundle["counts"]


def main() -> None:
    parser = argparse.ArgumentParser(description="W.O.L.F. Sky Sentinel 3D Star Atlas & Ledger")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_build = sub.add_parser("build", help="Download/seed HYG catalog + XNAV pulsars into SQLite WAL")
    p_build.add_argument("--max-mag", type=float, default=11.5, help="Faintest magnitude to store in SQLite")
    p_build.add_argument("--export-mag", type=float, default=7.5, help="Faintest magnitude to bundle in WebGL JSON")

    p_rec = sub.add_parser("record", help="Record a personal sighting or anomaly into the HLC ledger")
    p_rec.add_argument("--name", required=True, help="Target or sighting name")
    p_rec.add_argument("--category", default="SIGHTING", help="SIGHTING | ANOMALY | TRANSIENT | MEMORIAL")
    p_rec.add_argument("--ra", type=float, required=True, help="Right Ascension in degrees (0-360)")
    p_rec.add_argument("--dec", type=float, required=True, help="Declination in degrees (-90 to +90)")
    p_rec.add_argument("--dist", type=float, default=0.0, help="Estimated distance in light-years")
    p_rec.add_argument("--mag", type=float, default=None, help="Visual magnitude")
    p_rec.add_argument("--notes", default="", help="Observation notes")

    p_wp = sub.add_parser("waypoint", help="Pin a permanent custom/memorial waypoint in 3D space")
    p_wp.add_argument("--label", required=True, help="Waypoint label")
    p_wp.add_argument("--type", default="BEACON", help="BEACON | MEMORIAL | HOME | ANOMALY")
    p_wp.add_argument("--ra", type=float, required=True, help="Right Ascension in degrees")
    p_wp.add_argument("--dec", type=float, required=True, help="Declination in degrees")
    p_wp.add_argument("--dist", type=float, required=True, help="Distance in light-years")
    p_wp.add_argument("--color", default="#479c74", help="Hex color (desaturated industrial palette)")
    p_wp.add_argument("--dedication", default="", help="Dedication or mission note")

    p_nav = sub.add_parser("nav", help="Compute 3D flight vector between two stars with proper-motion drift")
    p_nav.add_argument("--from-star", default="Sol", help="Origin star name")
    p_nav.add_argument("--to-star", required=True, help="Destination star name")
    p_nav.add_argument("--years", type=float, default=0.0, help="Epoch offset in years from J2000")

    p_exp = sub.add_parser("export", help="Export compact atlas_nav.json for Three.js")
    p_exp.add_argument("--export-mag", type=float, default=7.5, help="Faintest magnitude for WebGL bundle")

    args = parser.parse_args()
    conn = connect_db()
    init_schema(conn)

    if args.cmd == "build":
        total = seed_catalog(conn, max_mag=args.max_mag)
        counts = export_webgl_atlas(conn, max_mag=args.export_mag)
        print(f"[ATLAS] Seeded {total} stars & XNAV pulsars into {DB_PATH}")
        print(f"[ATLAS] Exported WebGL packet -> {EXPORT_JSON}: {counts}")

    elif args.cmd == "record":
        entry = record_sighting(
            conn,
            target_name=args.name,
            category=args.category,
            ra_deg=args.ra,
            dec_deg=args.dec,
            dist_ly=args.dist,
            mag=args.mag,
            notes=args.notes,
        )
        export_webgl_atlas(conn)
        print(json.dumps(entry, indent=2))

    elif args.cmd == "waypoint":
        add_waypoint(
            conn,
            label=args.label,
            wp_type=args.type,
            ra_deg=args.ra,
            dec_deg=args.dec,
            dist_ly=args.dist,
            color_hex=args.color,
            dedication=args.dedication,
        )
        export_webgl_atlas(conn)
        print(f"[ATLAS] Pinned waypoint '{args.label}' and refreshed {EXPORT_JSON}")

    elif args.cmd == "nav":
        course = plot_course(conn, args.from_star, args.to_star, year_offset=args.years)
        print(json.dumps(course, indent=2))

    elif args.cmd == "export":
        counts = export_webgl_atlas(conn, max_mag=args.export_mag)
        print(f"[ATLAS] Exported WebGL packet -> {EXPORT_JSON}: {counts}")


if __name__ == "__main__":
    main()
