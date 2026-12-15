#!/usr/bin/env python3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DOCK_HTML = (
    '  <aside id="wolf-human-loop-dock" aria-label="Direct Human Line, Google Meet &amp; 911 Emergency Safeguard" '
    'style="margin-top:18px;padding:12px 14px;border-radius:10px;border:1px solid #38bdf8;background:#07101d;display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;">'
    '<strong>Direct Human &amp; Emergency Safeguard:</strong> '
    '<a href="tel:911" style="color:#fca5a5;font-weight:700;">Emergency 911</a> | '
    '<a href="tel:988" style="color:#93c5fd;font-weight:700;">Crisis Lifeline 988</a> | '
    '<a href="https://meet.google.com/" target="_blank" rel="noopener noreferrer" style="color:#6ee7b7;font-weight:700;">Live Google Meet Room</a> | '
    '<a href="sanctuary.html" style="color:#fde047;font-weight:700;">Priority One Sanctuary</a>'
    '</aside>\n  <script src="/assets/wolf_human_loop.js" defer></script>'
)

def normalize_html(path: Path) -> bool:
    raw = path.read_text(encoding="utf-8")
    if 'http-equiv="refresh"' in raw.lower():
        return False
    lines = raw.splitlines()
    rel = path.relative_to(ROOT)
    changed = False
    for idx, line in enumerate(lines, 1):
        updated = line.replace('src="assets/wolf_human_loop.js"', 'src="/assets/wolf_human_loop.js"')
        updated = updated.replace("src='assets/wolf_human_loop.js'", 'src="/assets/wolf_human_loop.js"')
        if updated != line:
            lines[idx - 1] = updated
            changed = True
            print(f"[AUTOFIX] {rel}:{idx}: normalized script path to /assets/wolf_human_loop.js")
    out = "\n".join(lines) + ("\n" if raw.endswith("\n") else "")
    if "/assets/wolf_human_loop.js" not in out:
        body_line = next((i for i, l in enumerate(lines, 1) if "</body>" in l.lower()), len(lines))
        if "</body>" in out:
            out = out.replace("</body>", f"{DOCK_HTML}\n</body>", 1)
        else:
            out += f"\n{DOCK_HTML}\n"
        changed = True
        print(f"[AUTOFIX] {rel}:{body_line}: injected static human-loop & 911 dock")
    if changed:
        path.write_text(out, encoding="utf-8")
    return changed

def main() -> None:
    count = sum(1 for f in sorted(ROOT.rglob("*.html")) if ".git" not in f.parts and normalize_html(f))
    print(f"[OK] wolf_autofix complete ({count} file(s) normalized)")

if __name__ == "__main__":
    main()
