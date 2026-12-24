#!/usr/bin/env python3
"""Schema-aware Merkle delta + hash-locked warning ack check for W.O.L.F. sidecars."""
import hashlib, json, pathlib, sys

ROOT = pathlib.Path(".")
MERKLE_PATH = ROOT / "manifests" / "wolf_board_merkle.json"
ACK_PATH = ROOT / "manifests" / "gate_acks.json"

def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def load_json(path: pathlib.Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default

def extract_hash_map(merkle) -> dict[str, str]:
    out: dict[str, str] = {}
    if isinstance(merkle, dict):
        for key in ("files", "hashes", "manifest"):
            sub = merkle.get(key)
            if isinstance(sub, dict):
                for p, v in sub.items():
                    if isinstance(v, str):
                        out[p] = v
                    elif isinstance(v, dict) and isinstance(v.get("sha256"), str):
                        out[p] = v["sha256"]
        entries = merkle.get("entries")
        if isinstance(entries, list):
            for item in entries:
                if isinstance(item, dict) and item.get("path") and item.get("sha256"):
                    out[item["path"]] = item["sha256"]
        if not out:
            for k, v in merkle.items():
                if isinstance(v, str) and len(v) == 64 and all(c in "0123456789abcdefABCDEF" for c in v):
                    out[k] = v
    return out

def main() -> int:
    merkle = load_json(MERKLE_PATH, {})
    acks = load_json(ACK_PATH, {"acks": []})

    print("=== W.O.L.F. FIB IMPROVE CHECK ===")
    print(f"Merkle sidecar: {'OK' if MERKLE_PATH.exists() else 'MISSING'} ({MERKLE_PATH})")
    print(f"Ack config    : {'OK' if ACK_PATH.exists() else 'MISSING'} ({len(acks.get('acks', []))} rule(s))")

    updated = False
    expired = 0
    acked = 0
    for entry in acks.get("acks", []):
        target = ROOT / entry["file"]
        if not target.exists():
            print(f"[MISS] {entry['rule']} {entry['file']}")
            continue
        cur = sha256_file(target)
        pinned = entry.get("pinned_sha256")
        if not pinned:
            entry["pinned_sha256"] = cur
            updated = True
            print(f"[PIN ] {entry['rule']} {entry['file']} -> {cur[:12]}...")
        elif pinned == cur:
            acked += 1
            print(f"[ACK ] {entry['rule']} {entry['file']} ({cur[:12]}... matches)")
        else:
            expired += 1
            print(f"[WARN] {entry['rule']} {entry['file']} (HASH CHANGED: pinned={pinned[:12]} cur={cur[:12]})")

    if updated:
        ACK_PATH.write_text(json.dumps(acks, indent=2) + "\n", encoding="utf-8")
        print(f"Pinned hashes saved to {ACK_PATH}")

    hmap = extract_hash_map(merkle)
    if hmap:
        changed = [p for p, old_h in hmap.items() if (ROOT / p).exists() and sha256_file(ROOT / p) != old_h.lower()]
        missing = [p for p in hmap if not (ROOT / p).exists()]
        print(f"Merkle delta  : {len(changed)} changed, {len(missing)} missing / {len(hmap)} tracked")
    else:
        print("Merkle delta  : no flat/mapped hashes detected")

    print(f"Ack summary   : acked={acked}, expired={expired}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
