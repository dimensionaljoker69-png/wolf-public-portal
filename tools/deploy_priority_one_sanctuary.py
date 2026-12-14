#!/usr/bin/env python3
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
import os
import re
import shutil
import time

STAMP = str(int(time.time()))

BANNER_HTML = """
<section id="wolf-priority-one-sanctuary" style="margin:14px auto;padding:16px 18px;max-width:1200px;background:linear-gradient(135deg,#171012 0%,#0b1613 100%);border:1px solid #b59038;border-radius:12px;color:#e2ebf2;">
  <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;">
    <div style="flex:1 1 300px;">
      <span style="display:inline-block;padding:3px 10px;border-radius:999px;background:rgba(140,29,36,0.32);border:1px solid #8c1d24;color:#f5c8cb;font-size:0.74rem;font-weight:800;letter-spacing:0.06em;">PRIORITY ONE // SAVE ALL LIFE FIRST</span>
      <h2 style="margin:8px 0 4px 0;font-size:1.18rem;color:#b59038;">Global Child Safety, Mental Health &amp; Offline Life-Saving Ark</h2>
      <p style="margin:0;font-size:0.9rem;color:#c7d5e0;">Every life comes first. Instant worldwide crisis lines, child protection contacts, and downloadable offline survival guides—with zero location tracking.</p>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:10px;">
      <a href="sanctuary.html" style="min-height:44px;padding:10px 16px;border-radius:8px;background:#2b0d10;border:1px solid #8c1d24;color:#ffd6d9;font-weight:800;text-decoration:none;display:inline-flex;align-items:center;">Open Sanctuary &amp; Lifelines</a>
      <a href="offline-ark/WOLF_Offline_Life_Saving_Ark.html" download="WOLF_Offline_Life_Saving_Ark.html" style="min-height:44px;padding:10px 16px;border-radius:8px;background:#13281f;border:1px solid #479c74;color:#dcf5e8;font-weight:800;text-decoration:none;display:inline-flex;align-items:center;">Save Offline Ark</a>
    </div>
  </div>
</section>
"""

if os.path.exists("index.html"):
    shutil.copy2("index.html", f"index.html.bak.{STAMP}")
    with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()
    if 'id="wolf-priority-one-sanctuary"' not in html:
        if "<main" in html.lower():
            html = re.sub(r'(<main[^>]*>)', r'\1\n' + BANNER_HTML, html, count=1, flags=re.I)
        elif "<body" in html.lower():
            html = re.sub(r'(<body[^>]*>)', r'\1\n' + BANNER_HTML, html, count=1, flags=re.I)
        with open("index.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("Wired Priority One Sanctuary banner into index.html")
    else:
        print("Priority One Sanctuary banner already present in index.html")
else:
    print("Note: index.html not found in current folder; sanctuary.html and offline-ark/ are ready.")
