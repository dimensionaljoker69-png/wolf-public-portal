#!/usr/bin/env bash
set -euo pipefail

echo "=== 1. Branch Check ==="
git status -sb

echo "=== 2. Cross-Mount Leakage (wolf-gamepad / vector_arena inside citadel) ==="
grep -rnE "wolf-gamepad|wolf_citadel_vector_arena|REQUIRE_HARDWARE_CONTROLLER" apps/citadel/ || echo "CLEAN: no arena/gamepad bleed in citadel"

echo "=== 3. Legacy 2D Canvas / Kill-Switch Hits ==="
grep -rnE "getContext\(['\"]2d['\"]\)|animation:\s*none\s*!important|transform:\s*none\s*!important" apps/citadel/index.html apps/vector-arena/index.html assets/wolf_chaos_cover_motion.css 2>/dev/null || true

echo "=== 4. Syntax Check (Inline Scripts, Termux Node v24 Safe) ==="
python3 - <<'CHK'
import re, subprocess, tempfile
from pathlib import Path

for f in ("apps/citadel/index.html", "apps/vector-arena/index.html"):
    p = Path(f)
    if not p.exists():
        continue
    html = p.read_text(encoding="utf-8")
    scripts = [
        m.group(2)
        for m in re.finditer(r"<script(\b[^>]*)>(.*?)</script>", html, re.S | re.I)
        if "src=" not in m.group(1).lower() and "application/ld+json" not in m.group(1).lower()
    ]
    combined = "\n;//---NEXT_SCRIPT---\n".join(scripts)
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
        tf.write(combined)
        tmp_path = tf.name
    res = subprocess.run(["node", "--check", tmp_path], capture_output=True, text=True)
    Path(tmp_path).unlink(missing_ok=True)
    if res.returncode == 0:
        print(f"OK: {f} ({len(scripts)} inline scripts)")
    else:
        print(f"FAIL: {f}\n{res.stderr}")
        raise SystemExit(1)
CHK
