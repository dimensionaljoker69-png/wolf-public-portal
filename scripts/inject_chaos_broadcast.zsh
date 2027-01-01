#!/usr/bin/env zsh
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
set -euo pipefail

TARGET="${1:-$HOME/git_prod/Zeus/apps/preview/chaos-broadcast.html}"
test -f "$TARGET" || { echo "MISSING_TARGET: $TARGET"; exit 1; }

cp "$TARGET" "${TARGET}.bak.wolf"

python3 - "$TARGET" <<'PYEOF'
import sys
from pathlib import Path

path = Path(sys.argv[1])
html = path.read_text(encoding="utf-8")
changed = []

mount_tag = '<div id="wolf-search-mount"></div>'
if mount_tag not in html:
    if "<body" in html:
        idx = html.find(">", html.find("<body"))
        if idx != -1:
            html = html[: idx + 1] + "\n  " + mount_tag + html[idx + 1 :]
            changed.append("mount")
    else:
        html = mount_tag + "\n" + html
        changed.append("mount")

script_tags = [
    '<script src="./wolf_abuse_report_button.js" defer></script>',
    '<script src="./wolf_user_skin_picker.js" defer></script>',
    '<script src="./wolf_search_bar.js" defer></script>',
]
missing_scripts = [t for t in script_tags if t not in html]
if missing_scripts:
    anchor = '<script src="./wolf_house_ads.js"></script>'
    block = "\n".join(missing_scripts)
    if anchor in html:
        html = html.replace(anchor, anchor + "\n" + block, 1)
    elif "</body>" in html:
        html = html.replace("</body>", block + "\n</body>", 1)
    else:
        html = html + "\n" + block + "\n"
    changed.extend(missing_scripts)

path.write_text(html, encoding="utf-8")
print("UPDATED:" + (", ".join(changed) if changed else "ALREADY_WIRED"))
PYEOF

grep -nE "wolf-search-mount|wolf_house_ads\.js|wolf_abuse_report_button\.js|wolf_user_skin_picker\.js|wolf_search_bar\.js" "$TARGET"
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
