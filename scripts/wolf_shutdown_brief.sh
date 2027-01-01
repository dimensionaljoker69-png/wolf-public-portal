#!/usr/bin/env bash
set -euo pipefail
REPO="${WOLF_REPO:-$HOME/git_prod/Zeus}"
OUT_DIR="$REPO/.wolf_telemetry"
BRIEF="$OUT_DIR/morning_brief.txt"
mkdir -p "$OUT_DIR"
cd "$REPO"

BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo unknown)"
TS="$(date -Iseconds)"
STATUS_SHORT="$(git status -s 2>/dev/null || true)"

cat <<EOB > "$BRIEF"
======================================================================
W.O.L.F. SHUTDOWN / MORNING BRIEFING
Generated : $TS
Repo/Branch: $REPO @ $BRANCH (ZERO commits/pushes until explicit seal)
Hub ID    : 1wkLmrFx9fg-hYeeLjGyzYmn0WS3gVmliWB_NhDuZTiI
======================================================================

WHAT WE BUILT THIS SESSION (Tri-Brain & Field Ops):
1. Brain 03 Mapping & Sync:
   - apps/preview/brain03_map.json & brain03_sheet_sync.js (queued Sheet flushes)
   - apps/preview/organism_funnel.js (NODE_LEFT / NODE_RIGHT routing, 300s floor)
   - apps/preview/brain03_apps_script_router.gs (LockService doPost tab router)
2. Sidecar Mimic Stack (fail-closed, non-destructive):
   - sidecar_shield_mimic.js (SHA-256 receipt chain) & sidecar_verify_chain.js
   - sidecar_nd_mimic.js (schema/hub/bay-lock quarantine)
   - sidecar_citadel_mimic.js (combo + dice telemetry hook)
   - chaos_dpad_controller.js, chaos_watch_mode.js, sidecar_add_walker_hud.js
   - wolf_skin.css + BAY-06 Turbotinker status strip in chaos-broadcast.html
3. Field Admin Gate (4-device pack carry):
   - apps/admin/field_admin_gate.js (field notes + JSON/CSV export)
   - apps/admin/index.html (Walker HUD + export copy bar)

LOCKED BOUNDARIES:
- BAY-02..05 customer bays remain locked; BAY-06 Turbotinker is the build lane.
- Keep CORTEX_URL.txt and local queues out of git history.

MORNING RE-ENTRY PLAYBOOK:
1. Verify JSON & JS syntax across apps/preview/ and apps/admin/.
2. Check sidecar receipt chain & quarantine count before any flush test.
3. Deploy/verify Apps Script doPost endpoint, then browser-check chaos-broadcast.html.
4. Only commit on testing-ground once you explicitly call the seal.

GIT STATUS (-s):
${STATUS_SHORT:-clean}
EOB

clear
cat "$BRIEF"
