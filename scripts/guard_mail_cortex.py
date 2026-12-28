#!/usr/bin/env python3
import json
import pathlib
import sys

ROOT = pathlib.Path.home() / "git_prod" / "Zeus"
TARGETS = ROOT / "scripts" / "clasp_targets.json"

def main():
    if not TARGETS.exists():
        print("MISSING scripts/clasp_targets.json", file=sys.stderr)
        sys.exit(2)
    data = json.loads(TARGETS.read_text(encoding="utf-8"))
    web_owners = [k for k, v in data.items() if v.get("owns_web_app")]
    if len(web_owners) != 1:
        print(f"COLLISION: expected exactly 1 web_app owner, got {web_owners}", file=sys.stderr)
        sys.exit(1)
    print(f"OK: single web_app owner = {web_owners[0]}")

if __name__ == "__main__":
    main()
