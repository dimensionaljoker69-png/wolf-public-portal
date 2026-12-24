#!/usr/bin/env python3
"""
🌀🧬🙃☯️🫠🧬🌀#I8A🍎
Build a non-destructive A/B Drive filing plan and Reincarnation disaster-recovery pointer.
Policy: QUARANTINE_PIN_ONLY_NO_DELETE (zero deletes, zero new Docs).
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

AB_MAP = {
    "Inbox (Needs Sorting)": "Current Architecture & Docs / Matrices_&_Sheets / Archive & Sealed Versions",
    "01_WOLF_CITADEL": "Archive & Sealed Versions (A-Storage)",
    "99_DUPLICATES_TO_DELETE": "Archive & Sealed Versions (A-Storage)",
    "00_INBOX": "Archive & Sealed Versions (A-Storage)",
    "WOLF_LEGACY_CAPS_ARCHIVE": "Archive & Sealed Versions (A-Storage)",
    "Reincarnation_Package": "Disaster Recovery Anchor (A-Pinned + Manifest Pointer)",
}

def main() -> int:
    if len(sys.argv) < 2:
        print("usage: wolf_ab_plan.py <drive_export_json>", file=sys.stderr)
        return 2
    src = Path(sys.argv[1])
    items = json.loads(src.read_text(encoding="utf-8"))

    loose_docs = []
    folders = []
    for item in items:
        mime = item.get("mimeType", "")
        parents = item.get("parents") or ([item["parentId"]] if item.get("parentId") else [])
        entry = {
            "title": item.get("title", ""),
            "mimeType": mime,
            "parents": parents,
            "url": item.get("viewUrl") or item.get("webViewLink") or "",
        }
        if mime == "application/vnd.google-apps.folder":
            folders.append(entry)
        elif mime == "application/vnd.google-apps.document" and not parents:
            loose_docs.append(entry)

    plan = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "policy": "QUARANTINE_PIN_ONLY_NO_DELETE",
        "create_new_docs": False,
        "ab_folder_map": AB_MAP,
        "reincarnation_anchor": {
            "folder": "Reincarnation_Package",
            "role": "cold_boot_recovery_pointer",
            "git_head": "4953287",
            "staging_sheets": [
                "[ARCHIVE_RAW_QUARANTINE]",
                "[STAGING_TRANSFER_BUFFER]",
            ],
        },
        "folder_count": len(folders),
        "root_loose_docs_count": len(loose_docs),
        "root_loose_docs": loose_docs,
    }

    tmpdir = Path(os.environ.get("TMPDIR", "/data/data/com.termux/files/usr/tmp"))
    tmpdir.mkdir(parents=True, exist_ok=True)
    out_path = tmpdir / "wolf_ab_plan.json"
    out_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    print(str(out_path))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
