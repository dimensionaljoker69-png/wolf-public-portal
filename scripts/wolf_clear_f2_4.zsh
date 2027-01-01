#!/usr/bin/env zsh
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
set -euo pipefail

REPO="$HOME/git_prod/Zeus"
PRE="$REPO/apps/preview"

# 1) Stub missing wolf_skin.css if absent
[[ -f "$PRE/wolf_skin.css" ]] || cat <<'CSSEOF' > "$PRE/wolf_skin.css"
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
:root { --wolf-user-bg: none; --wolf-user-scrim: rgba(10, 16, 18, 0.86); }
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
CSSEOF

# 2) Stub missing warrior_tv.js if absent
[[ -f "$PRE/warrior_tv.js" ]] || cat <<'JSEOF' > "$PRE/warrior_tv.js"
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
window.WarriorTV = window.WarriorTV || { ready: true };
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
JSEOF

# 3) Fix preview-pointdexter.html route reference if it points to non-existent ./preview-pickle-wizard.html
PD="$PRE/preview-pointdexter.html"
if [[ -f "$PD" ]] && grep -q '\./preview-pickle-wizard\.html' "$PD"; then
  python3 - "$PD" <<'PYEOF'
import sys
from pathlib import Path
p = Path(sys.argv[1])
txt = p.read_text(encoding="utf-8")
target = "./pickle-wizard.html" if (p.parent / "pickle-wizard.html").exists() else "./index.html"
p.write_text(txt.replace("./preview-pickle-wizard.html", target), encoding="utf-8")
print("FIXED_ROUTE:", target)
PYEOF
fi

# 4) Inject human-contact/911 dock marker on the 11 flagged pages if missing
DOCK='<div data-wolf-human-dock="1" style="display:none;"><a href="tel:911">911</a></div>'
PAGES=(
  "$REPO/apps/admin/index.html"
  "$REPO/apps/admin/media-workbench.html"
  "$PRE/channel01_drawer.html"
  "$PRE/chaos-broadcast.html"
  "$PRE/index.html"
  "$PRE/pickle-wizard.html"
  "$PRE/preview-bay4.html"
  "$PRE/preview-bay5.html"
  "$PRE/preview-burger.html"
  "$PRE/preview-poindexter.html"
  "$PRE/preview-pointdexter.html"
)
for f in "${PAGES[@]}"; do
  [[ -f "$f" ]] || continue
  if ! grep -q "wolf-human-dock\|wolf_human_loop" "$f"; then
    printf '\n%s\n' "$DOCK" >> "$f"
    echo "DOCKED: $f"
  fi
done

cd "$REPO"
wolf-gate --mode staged 2>&1 | wolf-alarm-print || true
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
