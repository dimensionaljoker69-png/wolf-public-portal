#!/usr/bin/env python3
import csv, hashlib, json, os, sys, time

def row_key(r):
    raw = "|".join(str(r.get(k, "")).strip() for k in ("timestamp_utc", "ra_deg", "dec_deg", "image_ref", "sha256"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

def load_rows(path):
    if path.endswith(".json"):
        data = json.load(open(path, "r", encoding="utf-8"))
        return data if isinstance(data, list) else data.get("captures", [])
    with open(path, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def bin_cell(ra_s, dec_s, step=15.0):
    try:
        ra = float(ra_s) % 360.0
        dec = max(-90.0, min(90.0, float(dec_s)))
        return f"R{int(ra // step):02d}_D{int((dec + 90.0) // step):02d}"
    except (TypeError, ValueError):
        return "UNINDEXED"

def main():
    if len(sys.argv) < 3:
        sys.exit("Usage: sky_sentinel_manifest.py <input.csv|json> <out_tiles.json>")
    inp, out = sys.argv[1], sys.argv[2]
    existing = {}
    if os.path.exists(out):
        prev = json.load(open(out, "r", encoding="utf-8"))
        for t in prev.get("tiles", []):
            existing[t["id"]] = t
    added = 0
    for r in load_rows(inp):
        tid = row_key(r)
        if tid in existing:
            continue
        existing[tid] = {
            "id": tid,
            "timestamp_utc": r.get("timestamp_utc", ""),
            "target": r.get("target_or_survey", r.get("target", "")),
            "ra_deg": r.get("ra_deg", ""),
            "dec_deg": r.get("dec_deg", ""),
            "alt_deg": r.get("alt_deg", ""),
            "az_deg": r.get("az_deg", ""),
            "fov_deg": r.get("fov_deg", "2.0"),
            "image_ref": r.get("image_ref", ""),
            "source_class": r.get("source_class", "CAPTURED_FRAME"),
            "sky_bin": bin_cell(r.get("ra_deg"), r.get("dec_deg")),
        }
        added += 1
    bins = {}
    for t in existing.values():
        bins[t["sky_bin"]] = bins.get(t["sky_bin"], 0) + 1
    payload = {
        "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_tiles": len(existing),
        "added_this_run": added,
        "coverage_bins": dict(sorted(bins.items())),
        "tiles": list(existing.values()),
    }
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"[OK] tiles={len(existing)} (+{added} new) bins={len(bins)} -> {out}")

if __name__ == "__main__":
    main()
