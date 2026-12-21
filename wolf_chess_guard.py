#!/usr/bin/env python3
"""W.O.L.F. Citadel Chess, Vector Arena, Forge & Gamepad Integrity Guard."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
GAME_HTMLS = [
    "apps/citadel/index.html",
    "apps/vector-arena/index.html",
    "apps/open_world/index.html",
]
FORGE_DIR = "apps/forge/dark-jester-hall"
GAMEPAD_JS = "apps/open_world/wolf_gamepad_engine.js"


def _node_check_file(node_bin: str, js_path: Path) -> str | None:
    res = subprocess.run([node_bin, "--check", str(js_path)], capture_output=True, text=True)
    if res.returncode == 0:
        return None
    err = (res.stderr or res.stdout or "JS syntax error").strip().splitlines()[-1]
    return f"{js_path.relative_to(REPO_ROOT)}: {err[:90]}"


def _node_check_inline_html(node_bin: str, html_path: Path) -> list[str]:
    errs: list[str] = []
    txt = html_path.read_text(encoding="utf-8", errors="ignore")
    script_re = re.compile(r"<script([^>]*)>([\s\S]*?)</script>", re.I)
    skip_re = re.compile(r"\bsrc\s*=|application/(?:ld\+)?json|importmap", re.I)
    for m in script_re.finditer(txt):
        attrs, body = m.group(1), m.group(2)
        if skip_re.search(attrs) or not body.strip():
            continue
        start_line = txt[: m.start(2)].count("\n") + 1
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
                tf.write(body)
                tmp_path = tf.name
            res = subprocess.run([node_bin, "--check", tmp_path], capture_output=True, text=True)
            if res.returncode != 0:
                raw = (res.stderr or res.stdout or "syntax error").strip()
                lm = re.search(r":(\d+)\b", raw)
                real_line = start_line + int(lm.group(1)) - 1 if lm else start_line
                errs.append(f"{html_path.relative_to(REPO_ROOT)}:{real_line}: {raw.splitlines()[-1][:80]}")
        finally:
            if tmp_path:
                Path(tmp_path).unlink(missing_ok=True)
    return errs


def run_audit() -> tuple[int, list[str], list[str]]:
    node_bin = shutil.which("node")
    passes: list[str] = []
    fails: list[str] = []

    for rel in GAME_HTMLS:
        p = REPO_ROOT / rel
        if not p.exists():
            fails.append(f"Missing game entrypoint: {rel}")
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if "/assets/wolf_human_loop.js" not in txt:
            fails.append(f"{rel}: missing /assets/wolf_human_loop.js safeguard dock")
        if node_bin:
            fails.extend(_node_check_inline_html(node_bin, p))
        passes.append(f"{rel}: OK")

    citadel_p = REPO_ROOT / "apps/citadel/index.html"
    if citadel_p.exists():
        ctxt = citadel_p.read_text(encoding="utf-8", errors="ignore")
        if "dark-jester-hall" not in ctxt:
            fails.append("apps/citadel/index.html: missing dark-jester-hall Forge wiring")

    forge_dir = REPO_ROOT / FORGE_DIR
    forge_files = sorted(forge_dir.glob("*.js")) if forge_dir.exists() else []
    if len(forge_files) < 5:
        fails.append(f"{FORGE_DIR}: expected >=5 JS modules, found {len(forge_files)}")
    elif node_bin:
        for f in forge_files:
            err = _node_check_file(node_bin, f)
            if err:
                fails.append(err)
        passes.append(f"Forge modules: {len(forge_files)} JS syntax OK")

    gp_p = REPO_ROOT / GAMEPAD_JS
    if not gp_p.exists():
        fails.append(f"Missing gamepad engine: {GAMEPAD_JS}")
    elif node_bin:
        err = _node_check_file(node_bin, gp_p)
        if err:
            fails.append(err)
        else:
            passes.append("Gamepad engine: syntax OK")

    return (0 if not fails else 1, passes, fails)


def main() -> int:
    rc, passes, fails = run_audit()
    if rc == 0:
        print(f"CHESS_GUARD GREEN ({len(passes)} checks passed)")
        for line in passes:
            print(f"  [PASS] {line}")
    else:
        print(f"CHESS_GUARD RED ({len(fails)} failure(s))")
        for line in fails:
            print(f"  [FAIL] {line}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
