# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
import json
import sys
from pathlib import Path

ROOT = Path("/data/data/com.termux/files/home/git_prod/Zeus")
PLAN_PATH = ROOT / ".wolf_sheet_cleanup_plan.json"
OUT_JSON = ROOT / ".wolf_sheet_plan_report.json"
OUT_TSV = ROOT / ".wolf_sheet_scrub_queue.tsv"


def load_plan(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing cleanup plan: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("policy", "keep", "archive_pin", "scrub_rows"):
        if key not in data:
            raise ValueError(f"Plan missing required key: {key}")
    return data


def collect_repo_refs(root: Path) -> str:
    chunks = []
    for candidate in (
        root / "scripts" / "wolf_sheets_sync.py",
        root / ".wolf_sheet_audit.json",
        root / ".wolf_quarantine_manifest.json",
        root / ".wolf_business_packet.json",
    ):
        if candidate.exists():
            chunks.append(candidate.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(chunks)


def main() -> int:
    plan = load_plan(PLAN_PATH)
    refs_text = collect_repo_refs(ROOT)

    keep = list(plan.get("keep", []))
    archive_pin = list(plan.get("archive_pin", []))
    scrub_rows = list(plan.get("scrub_rows", []))

    overlap = sorted(set(keep) & set(archive_pin))
    dup_keep = len(keep) - len(set(keep))
    dup_archive = len(archive_pin) - len(set(archive_pin))

    referenced_keep = [name for name in keep if name.split(" [")[0] in refs_text]
    referenced_archive = [name for name in archive_pin if name.split(" (")[0] in refs_text]

    report = {
        "signature": "🌀🧬🙃☯️🫠🧬🌀#I8A🍎",
        "policy": plan["policy"],
        "counts": {
            "keep": len(keep),
            "archive_pin": len(archive_pin),
            "scrub_rows": len(scrub_rows),
        },
        "integrity": {
            "overlap_keep_archive": overlap,
            "duplicate_keep_entries": dup_keep,
            "duplicate_archive_entries": dup_archive,
            "pin_only_enforced": plan["policy"] == "QUARANTINE_PIN_ONLY_NO_DELETE",
        },
        "repo_reference_hits": {
            "keep": referenced_keep,
            "archive_pin": referenced_archive,
        },
    }

    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    tsv_lines = ["bucket\ttarget\taction"]
    for item in scrub_rows:
        tsv_lines.append(f"scrub_rows\t{item}\tQUARANTINE_OR_REDACT_MANUAL")
    for item in archive_pin:
        tsv_lines.append(f"archive_pin\t{item}\tMOVE_TO_ARCHIVE_FOLDER_NO_DELETE")
    OUT_TSV.write_text("\n".join(tsv_lines) + "\n", encoding="utf-8")

    print(json.dumps(report["counts"]), "overlap=", len(overlap), "policy_ok=", report["integrity"]["pin_only_enforced"])
    print(f"Wrote {OUT_JSON} and {OUT_TSV}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
