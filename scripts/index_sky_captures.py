from datetime import datetime, timezone
import csv
import hashlib
import json
from pathlib import Path

CAPTURE_DIRS = [
    Path.home() / "storage" / "downloads",
    Path.home() / "wolf_public_portals" / "site_main" / "apps" / "sky_sentinel" / "captures",
]
OUT_JSON = Path.home() / "wolf_public_portals" / "site_main" / "apps" / "sky_sentinel" / "sky_captures_manifest.json"
OUT_CSV = Path.home() / "wolf_public_portals" / "site_main" / "apps" / "sky_sentinel" / "sky_captures_manifest.csv"
EXTS = {".png", ".jpg", ".jpeg", ".webp", ".fits", ".fit"}

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main() -> None:
    records = []
    seen_hashes = set()
    for base in CAPTURE_DIRS:
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in EXTS:
                continue
            if "sky" not in p.name.lower() and base == CAPTURE_DIRS[0]:
                continue
            digest = sha256_file(p)
            if digest in seen_hashes:
                continue
            seen_hashes.add(digest)
            stat = p.stat()
            records.append({
                "filename": p.name,
                "path": f"captures/{p.name}" if base == CAPTURE_DIRS[1] else p.name,
                "bytes": stat.st_size,
                "sha256": digest,
                "modified_utc": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
                "sheets_status": "PENDING_INGEST",
                "signature": "🌀🧬🙃☯️🫠🧬🌀#I8A🍎",
            })

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "count": len(records),
        "captures": records,
    }, indent=2), encoding="utf-8")

    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["filename", "path", "bytes", "sha256", "modified_utc", "sheets_status", "signature"],
        )
        writer.writeheader()
        writer.writerows(records)

    print(f"Indexed {len(records)} capture(s) -> {OUT_JSON} & {OUT_CSV}")

if __name__ == "__main__":
    main()
