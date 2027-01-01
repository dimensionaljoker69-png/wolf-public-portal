import csv, json, hashlib
from datetime import datetime, timezone
from pathlib import Path

targets_path = Path("outreach/targets.tsv")
pitch_path = Path("outreach/public_media_pitch.txt")
ledger_path = Path("outreach/dispatch_ledger.jsonl")

pitch_text = pitch_path.read_text(encoding="utf-8")
pitch_sha = hashlib.sha256(pitch_text.encode("utf-8")).hexdigest()[:12]

rows = list(csv.DictReader(targets_path.open("r", encoding="utf-8"), delimiter="\t"))
existing = set()
if ledger_path.exists():
    for line in ledger_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            existing.add(json.loads(line).get("target_key"))

appended = 0
now = datetime.now(timezone.utc).isoformat()
with ledger_path.open("a", encoding="utf-8") as out:
    for r in rows:
        key = f"{r['lane']}|{r['target']}|{pitch_sha}"
        if key in existing:
            continue
        rec = {
            "ts_utc": now,
            "target_key": key,
            "lane": r["lane"],
            "target": r["target"],
            "channel": r["channel"],
            "status": r.get("status", "drafted_unsent"),
            "pitch_sha": pitch_sha,
            "sent_receipt": None,
        }
        out.write(json.dumps(rec) + "\n")
        appended += 1

print(f"LEDGER_READY: total_rows={len(rows)} appended={appended} pitch_sha={pitch_sha}")
