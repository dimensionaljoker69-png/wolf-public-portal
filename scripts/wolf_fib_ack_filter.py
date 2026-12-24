#!/usr/bin/env python3
"""Filter gate log lines against hash-locked acks in manifests/gate_acks.json."""
import hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(".")
ACK_PATH = ROOT / "manifests" / "gate_acks.json"

def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main() -> int:
    log_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
    lines = log_path.read_text(encoding="utf-8", errors="ignore").splitlines() if (log_path and log_path.exists()) else sys.stdin.read().splitlines()

    acks_doc = json.loads(ACK_PATH.read_text(encoding="utf-8")) if ACK_PATH.exists() else {"acks": []}
    valid_acks = set()
    for a in acks_doc.get("acks", []):
        p = ROOT / a.get("file", "")
        pinned = a.get("pinned_sha256")
        if p.exists() and pinned and sha256_file(p) == pinned:
            valid_acks.add((a.get("rule", "").upper(), a.get("file", "")))

    raw_warns = 0
    acked_warns = 0
    remaining_warns = 0

    warn_re = re.compile(r"\[WARN\]\s*\[([A-Z0-9]+)\]\s*([^:\s]+):")
    for line in lines:
        m = warn_re.search(line)
        if m:
            raw_warns += 1
            rule, rel = m.group(1).upper(), m.group(2)
            if (rule, rel) in valid_acks:
                acked_warns += 1
                print(f"[ACKED] [{rule}] {rel}: hash-locked ack active")
                continue
            remaining_warns += 1
        print(line)

    print(f"ACK_FILTER_SUMMARY raw_warns={raw_warns} acked_warns={acked_warns} remaining_warns={remaining_warns}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
