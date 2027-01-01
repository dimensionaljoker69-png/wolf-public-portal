#!/usr/bin/env python3
import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OUT_DIR = Path.home() / "wolf_public_portals" / "site_main" / "apps" / "sky_sentinel" / "captures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT_DIR / "swpc_telemetry_receipts.json"
SUMMARY_PATH = OUT_DIR / "swpc_live_summary.json"

FEEDS = [
    ("swpc_kp_index.json", "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json"),
    ("swpc_solar_wind_mag.json", "https://services.swpc.noaa.gov/json/rtsw/rtsw_mag_1m.json"),
    ("swpc_solar_wind_plasma.json", "https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json"),
    ("swpc_xray_flux.json", "https://services.swpc.noaa.gov/json/goes/primary/xrays-6-hour.json"),
    ("nasa_apod_meta.json", "https://science.nasa.gov/wp-json/wp/v2/apod-basic"),
]

HEADERS = {
    "User-Agent": "WOLF-SkySentinel/1.2 (+https://warriorsoflightbeastmode.com)",
    "Accept": "application/json",
}
MAX_RETRIES = 3
RETRY_DELAY_SEC = 4


def atomic_write_bytes(path: Path, data: bytes) -> None:
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def first_active(records: list) -> dict | None:
    for row in records:
        if isinstance(row, dict) and row.get("active") is True:
            return row
    return records[0] if records else None


def latest_xray(records: list) -> dict | None:
    for row in reversed(records):
        if isinstance(row, dict) and row.get("energy") == "0.1-0.8nm":
            return row
    return records[-1] if records else None


def noaa_g_scale(kp_row: dict | None) -> str:
    kp = kp_row.get("Kp") if isinstance(kp_row, dict) else None
    if not isinstance(kp, (int, float)):
        return "UNKNOWN"
    if kp >= 9:
        return "G5"
    if kp >= 8:
        return "G4"
    if kp >= 7:
        return "G3"
    if kp >= 6:
        return "G2"
    if kp >= 5:
        return "G1"
    return "G0"


def compact_apod(records: list) -> dict | None:
    row = records[0] if records else None
    if not isinstance(row, dict):
        return None
    return {
        "date": row.get("date"),
        "title": row.get("title"),
        "media_type": row.get("media_type"),
        "url": row.get("url"),
        "hdurl": row.get("hdurl"),
        "permalink": row.get("permalink"),
    }


def main() -> None:
    existing_signature = "WOLF-SkySentinel/1.2"
    if LOG_PATH.exists():
        try:
            prev = json.loads(LOG_PATH.read_text(encoding="utf-8"))
            if prev.get("signature"):
                existing_signature = prev["signature"]
        except Exception:
            pass

    receipts = []
    parsed_payloads = {}

    for fname, url in FEEDS:
        entry = {"filename": fname, "url": url, "status": "SKIPPED", "attempts": 0}
        for attempt in range(1, MAX_RETRIES + 1):
            entry["attempts"] = attempt
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = resp.read()
                parsed = json.loads(data.decode("utf-8"))
                atomic_write_bytes(OUT_DIR / fname, data)
                parsed_payloads[fname] = parsed
                entry["status"] = "SAVED"
                entry["bytes"] = len(data)
                entry["records"] = len(parsed) if isinstance(parsed, list) else 1
                entry["sha256"] = hashlib.sha256(data).hexdigest()
                entry.pop("error", None)
                print(f"SAVED ({attempt}/{MAX_RETRIES}): {fname} [{len(data)} bytes | {entry['records']} rec]")
                break
            except urllib.error.HTTPError as exc:
                entry["status"] = "ERROR"
                entry["error"] = f"HTTP {exc.code}: {exc.reason}"
                print(f"RETRY {attempt}/{MAX_RETRIES} FAILED: {fname} -> {entry['error']}")
                if exc.code in (400, 401, 403, 404, 410):
                    break
            except Exception as exc:
                entry["status"] = "ERROR"
                entry["error"] = str(exc)
                print(f"RETRY {attempt}/{MAX_RETRIES} FAILED: {fname} -> {entry['error']}")
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY_SEC * attempt)
        receipts.append(entry)

    now_utc = datetime.now(timezone.utc).isoformat()

    atomic_write_bytes(
        LOG_PATH,
        json.dumps(
            {
                "fetched_utc": now_utc,
                "signature": existing_signature,
                "receipts": receipts,
            },
            indent=2,
            ensure_ascii=False,
        ).encode("utf-8"),
    )

    kp_list = parsed_payloads.get("swpc_kp_index.json") or []
    mag_list = parsed_payloads.get("swpc_solar_wind_mag.json") or []
    plasma_list = parsed_payloads.get("swpc_solar_wind_plasma.json") or []
    xray_list = parsed_payloads.get("swpc_xray_flux.json") or []
    apod_list = parsed_payloads.get("nasa_apod_meta.json") or []

    kp_latest = kp_list[-1] if kp_list else None
    summary = {
        "generated_utc": now_utc,
        "noaa_g_scale": noaa_g_scale(kp_latest),
        "kp_latest": kp_latest,
        "solar_wind_mag_latest": first_active(mag_list),
        "solar_wind_plasma_latest": first_active(plasma_list),
        "xray_flux_latest": latest_xray(xray_list),
        "apod_latest": compact_apod(apod_list),
    }
    atomic_write_bytes(
        SUMMARY_PATH,
        json.dumps(summary, indent=2, ensure_ascii=False).encode("utf-8"),
    )
    print(f"Summary written -> {SUMMARY_PATH} ({SUMMARY_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
