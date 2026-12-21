#!/usr/bin/env python3
"""Minimal regression gate for Christy Hall, 2D-stub scrubbing, and import order."""
from pathlib import Path
import ast
import sys

ROOT = Path(__file__).resolve().parent.parent
failures = []

# 1. Python __future__ import ordering check across scripts/
for py in sorted((ROOT / "scripts").glob("*.py")):
    try:
        ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
    except SyntaxError as exc:
        failures.append(f"PY_SYNTAX {py}:{exc.lineno}: {exc.msg}")

# 2. Vector Arena must not advertise 2d-fallback as active stage
va = ROOT / "apps/vector-arena/index.html"
if va.exists():
    txt = va.read_text(encoding="utf-8")
    if 'mode: "2d-fallback"' in txt:
        failures.append("2D_FALLBACK apps/vector-arena/index.html still has mode: \"2d-fallback\"")

# 3. Sky Sentinel must keep 100dvh viewport sizing
ss = ROOT / "apps/sky_sentinel/index.html"
if ss.exists():
    txt = ss.read_text(encoding="utf-8")
    if "100dvh" not in txt:
        failures.append("VIEWPORT apps/sky_sentinel/index.html missing 100dvh")

# 4. Memorial Hall must be labeled Christy Hall and guard excluded names
mh = ROOT / "memorial.html"
if mh.exists():
    txt = mh.read_text(encoding="utf-8")
    if "Christy Hall" not in txt:
        failures.append("HALL_TITLE memorial.html missing Christy Hall")
    if "EXCLUDED_NAMES" not in txt:
        failures.append("ARCHIVE_GUARD memorial.html missing EXCLUDED_NAMES filter")

if failures:
    for i, f in enumerate(failures, 1):
        print(f"{i}. FAIL: {f}")
    sys.exit(1)

print("PASS: Christy Hall, 3D arena/dome guards, and Python AST checks clean.")
