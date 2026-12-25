#!/usr/bin/env python3
"""Fibonacci UI density & duplicate-target gate for Zeus / W.O.L.F. portals."""
from __future__ import annotations
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".wolf_tmp"}
BUDGETS = {"index.html": 58, "marketplace.html": 45}
CTRL_RE = re.compile(r'<(button|a)\b([^>]*)>(.*?)</\1>', re.S | re.I)
BTN_RE = re.compile(r'class="[^"]*(?:btn|pill-btn|action-btn|crisis-btn|res-link)[^"]*"', re.I)
TARGET_RE = re.compile(r'(?:href|onclick)="([^"]+)"', re.I)
ALLOW_PREFIXES = ("switchModalTab(", "switchHouse(", "#")

def scan_html(path: Path) -> list[str]:
    html = path.read_text(encoding="utf-8", errors="ignore")
    targets = []
    for tag, attrs, _ in CTRL_RE.findall(html):
        if tag.lower() == "a" and not BTN_RE.search(attrs):
            continue
        m = TARGET_RE.search(attrs)
        if m:
            t = m.group(1).strip()
            if not t.startswith(ALLOW_PREFIXES):
                targets.append(t)
    issues = []
    rel = str(path.relative_to(ROOT))
    if rel in BUDGETS and len(targets) > BUDGETS[rel]:
        issues.append(f"WARN {rel}: tracked controls {len(targets)} > budget {BUDGETS[rel]}")
    for t, c in sorted(Counter(targets).items()):
        if c > 1 and t.startswith(("./", "window.print")) and "guardian_beacon" not in str(path):
            issues.append(f"WARN {rel}: duplicate target ({c}x) -> {t}")
    return issues

def main() -> int:
    issues: list[str] = []
    for p in sorted(ROOT.rglob("*.html")):
        if set(p.parts) & SKIP_DIRS:
            continue
        issues.extend(scan_html(p))
    if issues:
        for line in issues:
            print(line)
        return 1
    print("PASS wolf_ui_gate: all HTML portals clean")
    return 0

if __name__ == "__main__":
    sys.exit(main())
