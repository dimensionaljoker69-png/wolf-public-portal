#!/usr/bin/env bash
set -euo pipefail

REPO="/data/data/com.termux/files/home/git_prod/Zeus"
TELEM="$REPO/.wolf_telemetry"
HUB_ID="1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI"
MODE="${1:-boot}"
mkdir -p "$TELEM"
cd "$REPO"

BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo unknown)"
HEAD_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo none)"
TS="$(date -Iseconds)"

RECENT_FILES="$(find apps scripts -maxdepth 3 -type f 2>/dev/null | xargs -r ls -t 2>/dev/null | head -n 8 || true)"
STATUS_LINES="$(git status --porcelain 2>/dev/null || true)"

python3 - <<PY > "$TELEM/STATE.json"
import json, os

state = {
    "generated_at": os.environ.get("TS", "${TS}"),
    "mode": "${MODE}",
    "repo": "${REPO}",
    "branch": "${BRANCH}",
    "head": "${HEAD_SHA}",
    "hub_id": "${HUB_ID}",
    "commit_policy": "HOLD_UNTIL_EXPLICIT_SEAL",
    "active_lane": "BAY-06_TURBOTINKER",
    "locked_bays": ["BAY-02", "BAY-03", "BAY-04", "BAY-05"],
    "dirty_entries": [ln for ln in """${STATUS_LINES}""".splitlines() if ln.strip()],
    "recent_files": [ln for ln in """${RECENT_FILES}""".splitlines() if ln.strip()],
}
print(json.dumps(state, indent=2))
PY

cat <<EOB > "$TELEM/boot_context.txt"
W.O.L.F. WAKE BRIEF [$MODE @ $TS]
Lane   : $BRANCH ($HEAD_SHA) | Hold: NO commit/push until seal | Bays 02-05 LOCKED
Active : BAY-06 Turbotinker | apps/admin/ field gate + JSON/CSV | apps/preview/ sidecars
Recent : $(echo "$RECENT_FILES" | tr '\n' ' ')
Next   : Verify syntax (wolf-refresh gate) -> test flush/UI -> call seal when ready.
EOB

if [ "$MODE" = "shutdown" ] && [ -x "$REPO/scripts/wolf_shutdown_brief.sh" ]; then
  "$REPO/scripts/wolf_shutdown_brief.sh" >/dev/null || true
fi
