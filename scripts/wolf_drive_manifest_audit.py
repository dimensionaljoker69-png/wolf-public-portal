import json
import os
import sys
from pathlib import Path

def main() -> int:
    if len(sys.argv) < 2:
        print("usage: wolf_drive_manifest_audit.py <drive_export.json>", file=sys.stderr)
        return 2
    src = Path(sys.argv[1])
    items = json.loads(src.read_text(encoding="utf-8"))
    by_title = {}
    dupes = []
    docs_index = []
    for item in items:
        title = item.get("title", "")
        mime = item.get("mimeType", "")
        url = item.get("viewUrl") or item.get("webViewLink") or ""
        parents = item.get("parents") or ([item["parentId"]] if item.get("parentId") else [])
        key = (mime, title.strip().lower())
        by_title.setdefault(key, []).append({"title": title, "mimeType": mime, "parents": parents, "url": url})
        if mime == "application/vnd.google-apps.document":
            docs_index.append({"title": title, "url": url, "parents": parents})
    for _, group in by_title.items():
        if len(group) > 1:
            dupes.append(group)
    out = {
        "policy": "QUARANTINE_PIN_ONLY_NO_DELETE",
        "total_items": len(items),
        "duplicate_groups": len(dupes),
        "duplicates_quarantine_queue": dupes,
        "docs_url_index": docs_index,
    }
    tmpdir = Path(os.environ.get("TMPDIR", "/data/data/com.termux/files/usr/tmp"))
    tmpdir.mkdir(parents=True, exist_ok=True)
    target = tmpdir / "wolf_drive_audit.json"
    target.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(str(target))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
