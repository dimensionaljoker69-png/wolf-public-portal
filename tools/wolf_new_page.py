#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: #05080f; color: #e2e8f0; font-family: system-ui, -apple-system, sans-serif; line-height: 1.5; }}
    main {{ max-width: 1080px; margin: 0 auto; padding: 20px 16px 88px 16px; }}
    h1 {{ color: #38bdf8; margin-top: 0; }}
  </style>
</head>
<body>
  <main>
    <h1>{title}</h1>
    <p>Canonical W.O.L.F. portal page — pre-wired with direct human line, Google Meet &amp; 911 emergency safeguard.</p>
    <aside id="wolf-human-loop-dock" aria-label="Direct Human Line, Google Meet &amp; 911 Emergency Safeguard" style="margin-top:18px;padding:12px 14px;border-radius:10px;border:1px solid #38bdf8;background:#07101d;display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;">
      <strong>Direct Human &amp; Emergency Safeguard:</strong>
      <a href="tel:911" style="color:#fca5a5;font-weight:700;">Emergency 911</a> |
      <a href="tel:988" style="color:#93c5fd;font-weight:700;">Crisis Lifeline 988</a> |
      <a href="https://meet.google.com/" target="_blank" rel="noopener noreferrer" style="color:#6ee7b7;font-weight:700;">Live Google Meet Room</a> |
      <a href="sanctuary.html" style="color:#fde047;font-weight:700;">Priority One Sanctuary</a>
    </aside>
  </main>
  <script src="/assets/wolf_human_loop.js" defer></script>
</body>
</html>
"""

if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("Usage: python3 tools/wolf_new_page.py <filename.html> <Page Title>")
    out = ROOT / sys.argv[1]
    if out.exists():
        raise SystemExit(f"[ERR] {out.name} already exists")
    out.write_text(TEMPLATE.format(title=sys.argv[2]), encoding="utf-8")
    print(f"[OK] Generated gate-compliant page -> {out.name}")
