# W.O.L.F. Solo Operator Runbook (Zero-Dependency Manual)
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎

## A. Startup (Bring Up Core + Check State)
cd ~/git_prod/Zeus
git status -sb
# Check local AI / proxy health if running Termux services
curl -s http://127.0.0.1:9931/health || true
# Validate JSON and JS without hooks
python3 -m json.tool apps/preview/wolf_skin_library.json > /dev/null && echo "SKIN_OK"
node --check apps/preview/wolf_search_bar.js && echo "SEARCH_OK"

## B. Gate Triage (When Push Is Blocked)
cd ~/git_prod/Zeus
# 1) See exact branch & dirty files
git status -s
# 2) Run gate directly to read the real failure lines
wolf-gate --mode staged; echo "RC=$?"
# 3) If [F2] complains about ../assets/wolf_human_loop.js, verify where the file actually lives:
find . -name "wolf_human_loop.js"

## C. Clean Landing (Save Work Even If Remote Push Is Red)
cd ~/git_prod/Zeus
ARCHIVE="$HOME/.wolf_telemetry/archive_$(date +%F)"
mkdir -p "$ARCHIVE"
find apps scripts -name '*.bak.wolf' -exec mv -t "$ARCHIVE" {} + 2>/dev/null || true
git add -A
git commit -m "chore(solo): checkpoint testing-ground state" || true
git bundle create "$ARCHIVE/zeus_testing-ground_$(date +%H%M).bundle" testing-ground

## D. Push & Controlled Shutdown
cd ~/git_prod/Zeus
git push -u origin testing-ground || echo "PUSH_HELD_BY_GATE"
# Record end receipt if available
command -v ws-end >/dev/null 2>&1 && ws-end || true
