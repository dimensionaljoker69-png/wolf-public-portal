#!/usr/bin/env bash
set -euo pipefail

STEP_LABEL="${1:-CHECK}"
NEXT_MOVE="${2:-Continue top-to-bottom queue.}"
ERR_FILE="${3:-}"
HEAD_SHORT="$(git rev-parse --short HEAD 2>/dev/null || echo 'detached')"
BRANCH="$(git branch --show-current 2>/dev/null || echo 'detached')"
MOD_COUNT="$(git status --short 2>/dev/null | wc -l | tr -d ' ')"

if [ -f scripts/wolf_hud.py ]; then
  python3 scripts/wolf_hud.py \
    --status GREEN \
    --happening "Federation Gate GREEN | ${BRANCH} @ ${HEAD_SHORT} | step=${STEP_LABEL}" \
    --readout "Delta Entries : ${MOD_COUNT} (tracked + quarantine)" \
    --readout "Dry-Run Log   : ${ERR_FILE:-none}" \
    --next "${NEXT_MOVE}" || true
fi

echo "--- DIAGNOSTICS / NUMBERED LINES (exit=0) ---"
if [ -n "$ERR_FILE" ] && [ -f "$ERR_FILE" ]; then
  awk '{printf "%3d | %s\n", NR, $0}' "$ERR_FILE" | tail -n 25
else
  git status --short | awk '{printf "%3d | %s\n", NR, $0}'
  grep -nE "WOLF_UI_TRIGGERS_WIRED|wolfUi" apps/open_world/index.html | awk '{printf "%3d | %s\n", NR, $0}' || true
fi
echo "---------------------------------------------"
