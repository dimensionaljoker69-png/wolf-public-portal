#!/usr/bin/env python3
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
import json
import subprocess
import sys
from pathlib import Path

DOMAINS = [
    ("apps/sky_sentinel/", "Sky Sentinel Dome"),
    ("apps/open_world/", "Open-World & Game Hub"),
    ("apps/guardian_beacon/", "Guardian Beacon"),
    ("apps/citadel/", "Citadel"),
    ("sanctuary.html", "Priority One Sanctuary"),
    ("memorial.html", "Memorial Hall"),
    ("customer_hub.html", "Customer Hub"),
    ("assets/", "Shared Portal Assets"),
    ("tools/", "Governance & Audit Tools"),
]


def sh(*args: str) -> str:
    return subprocess.check_output(args, text=True).strip()


def classify(path: str) -> str:
    for prefix, label in DOMAINS:
        if path.startswith(prefix) or path == prefix:
            return label
    return "Root / Config"


def main() -> int:
    prev_head = sh("git", "log", "-1", "--oneline", "HEAD")
    main_head = sh("git", "log", "-1", "--oneline", "main")
    staged = [ln for ln in sh("git", "diff", "--cached", "--name-status").splitlines() if ln.strip()]
    stat = sh("git", "diff", "--cached", "--stat")

    print("=== SNAPSHOT 1: PREVIOUS BASELINE ===")
    print(f"  HEAD (testing-ground): {prev_head}")
    print(f"  MAIN (production)    : {main_head}")
    print("\n=== SNAPSHOT 2: CURRENT STAGED DELTA ===")
    if not staged:
        print("  (no staged changes)")
        return 0

    touched_domains = set()
    for row in staged:
        parts = row.split("\t", 1)
        status = parts[0]
        fpath = parts[1] if len(parts) > 1 else ""
        if "OPERATION_TORCH" in fpath:
            print(f"[BLOCKED] Private Torch file staged in public repo: {fpath}")
            return 1
        dom = classify(fpath)
        touched_domains.add(dom)
        print(f"  [{status}] {fpath}  -->  ({dom})")

    print("\n=== CROSS-FIRE & DOMAIN ISOLATION SUMMARY ===")
    print(f"  Active Domains Touched ({len(touched_domains)}): {', '.join(sorted(touched_domains))}")
    print(stat)

    for fn in ("sanctuary.html", ".gitignore"):
        diff_txt = sh("git", "diff", "--cached", "--unified=1", "--", fn)
        if diff_txt:
            print(f"\n--- Exact Diff: {fn} ---")
            print(diff_txt)

    return 0


if __name__ == "__main__":
    sys.exit(main())
