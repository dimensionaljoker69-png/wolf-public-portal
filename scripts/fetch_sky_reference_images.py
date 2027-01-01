from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.request

OUT_DIR = Path.home() / "wolf_public_portals" / "site_main" / "apps" / "sky_sentinel" / "captures"
LOG_PATH = OUT_DIR / "fetch_receipts.json"

SOURCES = [
    ("noaa_goes16_suvi_195.jpg", "https://services.swpc.noaa.gov/images/animations/suvi/primary/195/latest.png"),
    ("noaa_lasco_c2.jpg", "https://services.swpc.noaa.gov/images/animations/lasco-c2/latest.jpg"),
    ("nasa_apod_latest.jpg", "https://apod.nasa.gov/apod/image/2401/placeholder.jpg"),
]

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    receipts = []
    req_headers = {"User-Agent": "WOLF-SkySentinel/1.0 (+https://warriorsoflightbeastmode.com)"}

    for filename, url in SOURCES:
        if filename == "nasa_apod_latest.jpg":
            _meta = OUT_DIR / "nasa_apod_meta.json"
            if _meta.exists():
                try:
                    _rows = json.loads(_meta.read_text(encoding="utf-8"))
                    if isinstance(_rows, list):
                        for _r in _rows:
                            if (
                                isinstance(_r, dict)
                                and _r.get("media_type") == "image"
                                and isinstance(_r.get("hdurl"), str)
                                and _r["hdurl"].startswith("http")
                            ):
                                url = _r["hdurl"]
                                break
                except Exception:
                    pass
        dest = OUT_DIR / filename
        entry = {"filename": filename, "url": url, "status": "SKIPPED"}
        try:
            req = urllib.request.Request(url, headers=req_headers)
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = resp.read()
                ctype = resp.headers.get("Content-Type", "")
                if not data or "text/html" in ctype.lower():
                    entry["status"] = "NON_IMAGE_RESPONSE"
                    entry["content_type"] = ctype
                else:
                    dest.write_bytes(data)
                    entry["status"] = "SAVED"
                    entry["bytes"] = len(data)
                    entry["sha256"] = sha256_bytes(data)
        except Exception as exc:
            entry["status"] = "ERROR"
            entry["error"] = str(exc)
        receipts.append(entry)
        print(f"{entry['status']}: {filename}")

    LOG_PATH.write_text(json.dumps({
        "fetched_utc": datetime.now(timezone.utc).isoformat(),
        "receipts": receipts,
    }, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
