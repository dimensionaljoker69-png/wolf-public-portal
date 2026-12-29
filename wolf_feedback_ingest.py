import hashlib, json, os, urllib.request
from datetime import datetime, timezone

ENDPOINT = os.environ["WOLF_SHEET_SYNC_URL"]
OUT_FILE = os.path.expanduser("~/git_prod/Zeus/feedback_queue.jsonl")

def pull_feedback():
    req = urllib.request.Request(f"{ENDPOINT}?action=feedback_inbox", method="GET")
    with urllib.request.urlopen(req, timeout=20) as resp:
        items = json.loads(resp.read().decode("utf-8"))

    seen = set()
    if os.path.exists(OUT_FILE):
        with open(OUT_FILE, "r", encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                seen.add(rec["fp"])

    with open(OUT_FILE, "a", encoding="utf-8") as out:
        for row in items:
            payload = json.dumps(row, sort_keys=True)
            fp = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
            if fp in seen:
                continue
            record = {
                "fp": fp,
                "ingested_at": datetime.now(timezone.utc).isoformat(),
                "status": "new",
                "data": row,
            }
            out.write(json.dumps(record) + "\n")

if __name__ == "__main__":
    pull_feedback()
