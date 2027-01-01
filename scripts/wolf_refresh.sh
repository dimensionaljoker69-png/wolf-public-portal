#!/usr/bin/env bash
set -euo pipefail

REPO="/data/data/com.termux/files/home/git_prod/Zeus"
HUB_ID="1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI"
CMD="${1:-all}"
cd "$REPO"

run_gate() {
  python3 - <<PY
import glob, json, subprocess
from pathlib import Path

hub = "${HUB_ID}"
errors = []

for p in sorted(glob.glob("apps/preview/*.json")):
    data = json.loads(Path(p).read_text())
    if isinstance(data, dict):
        gid = data.get("hub_id") or data.get("cortex_hub_id")
        if gid and gid != hub:
            errors.append(f"HUB mismatch in {p}: {gid}")
    print("JSON OK ", p)

for p in sorted(glob.glob("apps/preview/*.js")) + sorted(glob.glob("apps/admin/*.js")):
    res = subprocess.run(["node", "--check", p], capture_output=True, text=True)
    if res.returncode != 0:
        errors.append(f"JS FAIL {p}: {res.stderr.strip()}")
    else:
        print("JS OK   ", p)

for bay in ["preview-poindexter.html", "pickle-wizard.html", "preview-bay4.html", "preview-bay5.html"]:
    fp = Path("apps/preview") / bay
    if not fp.exists() or fp.stat().st_size == 0:
        errors.append(f"MISSING/EMPTY BAY: {bay}")
    else:
        print("BAY OK  ", bay)

if errors:
    print("GATE FAIL:")
    for e in errors:
        print(" -", e)
    raise SystemExit(1)
print("WOLF REFRESH GATE: PASS")
PY
}

run_brief() {
  if [ -x "$REPO/scripts/wolf_shutdown_brief.sh" ]; then
    "$REPO/scripts/wolf_shutdown_brief.sh"
  else
    git status -s
  fi
}

run_ops() {
  echo "BRANCH : $(git rev-parse --abbrev-ref HEAD)"
  echo "HEAD   : $(git rev-parse --short HEAD)"
  echo "TMUX   : $(tmux ls 2>/dev/null | tr '\n' '; ' || echo 'none')"
  echo "PORTS  : $(ss -tln 2>/dev/null | awk '/:(8090|8097|8098)\b/{print $4}' | tr '\n' ' ' || echo 'check-manual')"
  echo "STATUS :"
  git status -s
}

case "$CMD" in
  gate)  run_gate ;;
  brief) run_brief ;;
  ops)   run_ops ;;
  all)   run_gate && run_brief ;;
  *)
    echo "Usage: wolf_refresh.sh [all|gate|brief|ops]"
    exit 2
    ;;
esac
