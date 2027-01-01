#!/usr/bin/env zsh
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
set -euo pipefail

REPO="$HOME/git_prod/Zeus"
PRE="$REPO/apps/preview"
ARCHIVE="$HOME/.wolf_telemetry/archive_2027-01-01"
mkdir -p "$ARCHIVE"

# 1) Create minimal stubs only if the referenced [F2] files are missing
if [[ ! -f "$PRE/wolf_house_ads.js" ]]; then
  cat <<'JSEOF' > "$PRE/wolf_house_ads.js"
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
window.WolfHouseAds = window.WolfHouseAds || { ready: true, slots: [] };
/* 🌀🧬🙃☯️🫠🧬🌀#I8A🍎 */
JSEOF
  echo "STUBBED: apps/preview/wolf_house_ads.js"
fi

for page in customer-logistics.html customer-media-reel.html; do
  if [[ ! -f "$PRE/$page" ]]; then
    cat <<HTMLEOF > "$PRE/$page"
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>W.O.L.F. // ${page%.html}</title>
</head>
<body style="background:#080b0e;color:#e6ece8;font-family:system-ui,sans-serif;padding:24px;">
  <h1>${page%.html}</h1>
  <p><a href="./chaos-broadcast.html" style="color:#39ff88;">Back to Chaos Broadcast</a></p>
</body>
</html>
HTMLEOF
    echo "STUBBED: apps/preview/$page"
  fi
done

# 2) Check channel01_drawer.html for missing </html> and back up before closing
DRAWER="$PRE/channel01_drawer.html"
if [[ -f "$DRAWER" ]] && ! grep -qi "</html>" "$DRAWER"; then
  cp "$DRAWER" "$ARCHIVE/channel01_drawer.html.bak"
  printf '\n</div>\n</section>\n</html>\n' >> "$DRAWER"
  echo "CLOSED_HTML: apps/preview/channel01_drawer.html (backup in $ARCHIVE)"
fi

# 3) Surface FORBID-001 context without guessing edits
COMBOS="$PRE/citadel_combos_13.json"
if [[ -f "$COMBOS" ]]; then
  echo "--- FORBID-001 CONTEXT (citadel_combos_13.json:6-12) ---"
  nl -ba "$COMBOS" | sed -n '6,12p'
fi

# 4) Re-run staged gate with alarm coloring
cd "$REPO"
if command -v wolf-alarm-print >/dev/null 2>&1; then
  wolf-gate --mode staged 2>&1 | wolf-alarm-print
elif [[ -x "$HOME/.local/bin/wolf-alarm-print" ]]; then
  wolf-gate --mode staged 2>&1 | "$HOME/.local/bin/wolf-alarm-print"
else
  wolf-gate --mode staged
fi
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
