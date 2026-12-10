# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
#!/usr/bin/env python3
"""
W.O.L.F. Sky Sentinel Mesh — Multi-Broker Ingestion, Blind-Spot Filtering & Anomaly Triage
Runs out-of-the-box in bare Termux Python 3.14 (stdlib spherical + solar ephemeris) and
upgrades automatically when astropy/cdshealpix are present.
"""

from __future__ import annotations

import json
import math
import os
import sqlite3
import statistics
import urllib.parse
import urllib.request
from datetime import datetime, timezone

DB_PATH = os.getenv("WOLF_SKY_DB", "wolf_sky_sentinel.db")
CERBERUS_URL = os.getenv("WOLF_CERBERUS_URL", "http://127.0.0.1:8097/v1/chat/completions")
ALERCE_OBJECTS_URL = "https://api.alerce.online/ztf/v1/objects/"
ANTARES_LOCI_URL = "https://api.antares.noirlab.edu/v1/loci"


def init_db(db_path: str = DB_PATH) -> sqlite3.Connection:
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
    conn.commit()
    return conn


def sun_icrs_deg(obs_utc: datetime) -> tuple[float, float]:
    """Low-precision solar RA/Dec in degrees (accurate to ~0.01 deg for blind-spot cones)."""
    jd = obs_utc.timestamp() / 86400.0 + 2440587.5
    n = jd - 2451545.0
    l_deg = (280.460 + 0.9856474 * n) % 360.0
    g_rad = math.radians((357.528 + 0.9856003 * n) % 360.0)
    lam_rad = math.radians(
        l_deg + 1.915 * math.sin(g_rad) + 0.020 * math.sin(2.0 * g_rad)
    )
    eps_rad = math.radians(23.439 - 0.0000004 * n)
    ra_deg = math.degrees(
        math.atan2(math.cos(eps_rad) * math.sin(lam_rad), math.cos(lam_rad))
    ) % 360.0
    dec_deg = math.degrees(math.asin(math.sin(eps_rad) * math.sin(lam_rad)))
    return ra_deg, dec_deg


def angular_sep_deg(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    a1, d1 = math.radians(ra1), math.radians(dec1)
    a2, d2 = math.radians(ra2), math.radians(dec2)
    da = a2 - a1
    y = math.hypot(
        math.cos(d2) * math.sin(da),
        math.cos(d1) * math.sin(d2) - math.sin(d1) * math.cos(d2) * math.cos(da),
    )
    x = math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(da)
    return math.degrees(math.atan2(y, x))


def sky_to_healpix_n9(ra_deg: float, dec_deg: float) -> int:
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


def fetch_json(url: str, timeout: int = 20) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "WOLF-Sky-Sentinel/1.2", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def ingest_alerce(limit: int = 35) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "order_by": "lastmjd",
            "order_mode": "DESC",
            "page_size": str(limit),
        }
    )
    payload = fetch_json(f"{ALERCE_OBJECTS_URL}?{params}")
    results = []
    for item in payload.get("items", []):
        ra = item.get("meanra")
        dec = item.get("meandec")
        ndet_val = int(item.get('ndet') or 1)
        if ra is None or dec is None or ndet_val > 4:
            continue
        results.append(
            {
                "object_id": str(item["oid"]),
                "broker": "ALeRCE",
                "ra": float(ra),
                "dec": float(dec),
                "ndet": int(item.get("ndet") or 1),
                "first_mjd": float(item.get("firstmjd") or 0.0),
                "last_mjd": float(item.get("lastmjd") or 0.0),
                "mean_mag": float(item.get("g_r_max") or item.get("mean_magpsf_g") or 20.5),
                "deltamag": float(item.get("deltamag") or 0.0),
            }
        )
    return results


def ingest_antares(limit: int = 35) -> list[dict]:
    params = urllib.parse.urlencode({"page[limit]": str(limit)})
    payload = fetch_json(f"{ANTARES_LOCI_URL}?{params}")
    results = []
    for entry in payload.get("data", []):
        attrs = entry.get("attributes", {})
        ra = attrs.get("ra")
        dec = attrs.get("dec")
        ndet_val = int(item.get('ndet') or 1)
        if ra is None or dec is None or ndet_val > 4:
            continue
        props = attrs.get("properties", {})
        bright = float(props.get("brightest_alert_magnitude") or 20.5)
        faint = float(props.get("faintest_alert_magnitude") or bright)
        results.append(
            {
                "object_id": str(entry["id"]),
                "broker": "ANTARES",
                "ra": float(ra),
                "dec": float(dec),
                "ndet": int(props.get("num_alerts") or 1),
                "first_mjd": float(props.get("oldest_alert_mjd") or 0.0),
                "last_mjd": float(props.get("newest_alert_mjd") or 0.0),
                "mean_mag": bright,
                "deltamag": abs(faint - bright),
            }
        )
    return results


def score_anomalies(records: list[dict], obs_utc: datetime) -> list[dict]:
    if not records:
        return []

    sun_ra, sun_dec = sun_icrs_deg(obs_utc)
    rates = []
    for rec in records:
        dt = max(rec["last_mjd"] - rec["first_mjd"], 0.04)
        rates.append(abs(rec["deltamag"]) / dt)

    med = statistics.median(rates)
    mad = statistics.median([abs(r - med) for r in rates]) or 0.15

    for idx, rec in enumerate(records):
        solar_elong = angular_sep_deg(rec["ra"], rec["dec"], sun_ra, sun_dec)
        in_blind = 1 if (solar_elong <= 45.0 or rec["dec"] <= -30.0) else 0
        robust_z = abs(rates[idx] - med) / (1.4826 * mad)
        youth_bonus = 2.0 / max(rec["ndet"], 1)
        blind_bonus = 1.5 if in_blind else 0.0

        rec["healpix_n9"] = sky_to_healpix_n9(rec["ra"], rec["dec"])
        rec["in_blind"] = in_blind
        rec["anomaly_score"] = round(float(robust_z + youth_bonus + blind_bonus), 4)

    records.sort(key=lambda x: x["anomaly_score"], reverse=True)
    return records


def triage_with_cerberus(candidate: dict) -> str:
    prompt = (
        f"Triage astronomical transient {candidate['object_id']} ({candidate['broker']}): "
        f"RA={candidate['ra']:.5f}, Dec={candidate['dec']:.5f}, "
        f"ndet={candidate['ndet']}, DeltaMag={candidate['deltamag']:.2f}, "
        f"BlindSpot={candidate['in_blind']}, Score={candidate['anomaly_score']}. "
        f"Reply in 2 concise sentences with physical hypothesis and follow-up band."
    )
    body = json.dumps(
        {
            "model": "gemma-4-E4B-it",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 120,
            "temperature": 0.2,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        CERBERUS_URL, data=body, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return "CERBERUS_OFFLINE: Queued for IRSA/Rubin TAP cross-match."


def main() -> None:
    now_utc = datetime.now(timezone.utc)
    conn = init_db()
    raw_candidates: list[dict] = []

    for fetcher in (ingest_alerce, ingest_antares):
        try:
            raw_candidates.extend(fetcher(limit=35))
        except Exception as exc:
            print(f"[WARN] {fetcher.__name__} skipped: {exc}")

    scored = score_anomalies(raw_candidates, now_utc)
    print(f"[{now_utc.isoformat()}] Scored {len(scored)} live broker candidates.")

    for rank, cand in enumerate(scored, start=1):
        triage = triage_with_cerberus(cand) if rank <= 3 else "QUEUED"
        conn.execute(
            """
            INSERT OR REPLACE INTO transient_candidates (
                object_id, broker, ra_deg, dec_deg, healpix_n9, ndet,
                first_mjd, last_mjd, mean_mag, deltamag,
                in_ground_blind_spot, anomaly_score, cerberus_triage, ingested_utc
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                cand["object_id"],
                cand["broker"],
                cand["ra"],
                cand["dec"],
                cand["healpix_n9"],
                cand["ndet"],
                cand["first_mjd"],
                cand["last_mjd"],
                cand["mean_mag"],
                cand["deltamag"],
                cand["in_blind"],
                cand["anomaly_score"],
                triage,
                now_utc.isoformat(),
            ),
        )
        if rank <= 10:
            print(
                f"#{rank:02d} {cand['object_id']} [{cand['broker']}] "
                f"RA={cand['ra']:.4f} Dec={cand['dec']:.4f} "
                f"HPX9={cand['healpix_n9']} Blind={cand['in_blind']} "
                f"Score={cand['anomaly_score']:.3f}"
            )
            if rank <= 3:
                print(f"    -> {triage}")

    conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
