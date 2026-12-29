#!/usr/bin/env python3
import hashlib
import json
import pathlib
import sys
from datetime import datetime, timezone

ROOT = pathlib.Path.home() / "git_prod" / "Zeus"
PLAN = ROOT / ".wolf_sheet_cleanup_plan.json"
SNAP_DIR = pathlib.Path.home() / "wolf_staging_warehouse" / "sheet_snapshots"
QUARANTINE_ACTIVE = pathlib.Path.home() / "wolf_staging_warehouse" / "appscripts" / "intelligence_email"
SIGNATURE = "🌀🧬🙃☯️🫠🧬🌀#I8A🍎"

MAX_TABS = 25
MAX_ROWS_PER_TAB = 50000

def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def fib_band(n: int) -> list[int]:
    seq = [1, 1]
    while seq[-1] < max(n, 13):
        seq.append(seq[-1] + seq[-2])
    return seq

def latest_previous_receipt(snap_dir: pathlib.Path):
    receipts = sorted(snap_dir.glob("guard_receipt_*.json"))
    return receipts[-1] if receipts else None

def main():
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    prev_path = latest_previous_receipt(SNAP_DIR)
    prev_hash = None
    if prev_path:
        try:
            prev_hash = json.loads(prev_path.read_text(encoding="utf-8")).get("plan_sha256")
        except Exception:
            prev_hash = None

    snapshots = [p for p in SNAP_DIR.iterdir() if p.is_file() and not p.name.startswith("guard_receipt_")]
    plan_exists = PLAN.exists()
    plan_hash = sha256_file(PLAN) if plan_exists else None

    plan_valid_json = False
    plan_keys_ok = False
    if plan_exists:
        try:
            data = json.loads(PLAN.read_text(encoding="utf-8"))
            plan_valid_json = isinstance(data, dict)
            plan_keys_ok = plan_valid_json and len(data) > 0
        except Exception:
            plan_valid_json = False

    warnings = []
    errors = []
    if not plan_exists:
        errors.append("missing_.wolf_sheet_cleanup_plan.json")
    elif not plan_valid_json:
        errors.append("invalid_json_in_cleanup_plan")
    if not snapshots:
        warnings.append("no_sheet_snapshot_artifacts_found")
    if QUARANTINE_ACTIVE.exists():
        warnings.append("intelligence_email_still_in_active_appscripts")
    if prev_hash and plan_hash and prev_hash != plan_hash:
        warnings.append("plan_sha256_changed_since_last_receipt")

    receipt = {
        "signature": SIGNATURE,
        "utc": stamp,
        "status": "FAIL" if errors else ("WARN" if warnings else "PASS"),
        "plan_exists": plan_exists,
        "plan_valid_json": plan_valid_json,
        "plan_keys_ok": plan_keys_ok,
        "plan_sha256": plan_hash,
        "previous_plan_sha256": prev_hash,
        "snapshot_count": len(snapshots),
        "max_recommended_tabs": MAX_TABS,
        "max_recommended_rows_per_tab": MAX_ROWS_PER_TAB,
        "fibonacci_scale": fib_band(MAX_TABS),
        "require_snapshot_before_prune": True,
        "warnings": warnings,
        "errors": errors,
    }

    out = SNAP_DIR / f"guard_receipt_{stamp}.json"
    out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"[{receipt['status']}] Wrote sheet guard receipt: {out}")
    if warnings:
        print("WARNINGS:", ", ".join(warnings), file=sys.stderr)
    if errors:
        print("ERRORS:", ", ".join(errors), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
