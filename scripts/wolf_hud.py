#!/usr/bin/env python3
"""W.O.L.F. Citadel Reusable Left-Rail Emoji HUD + RED Code Inspector."""
from __future__ import annotations
import subprocess

import argparse
import re
import shutil
import sys
import textwrap
from pathlib import Path
from typing import Iterable

BRAND_TAG = "\U0001f300\U0001f9ec\U0001f643\u262f\ufe0f\U0001fae0\U0001f9ec\U0001f300#I8A\U0001f34e"


def _bar_width() -> int:
    cols = shutil.get_terminal_size((72, 24)).columns
    return max(46, min(cols - 2, 74))


def _emit_wrapped(prefix: str, text: str, width: int) -> list[str]:
    inner = max(24, width - len(prefix) - 2)
    wrapped = textwrap.wrap(str(text), width=inner) or [""]
    out = [f"{prefix}{wrapped[0]}"]
    for line in wrapped[1:]:
        out.append(f"\u2503   {line}")
    return out


def format_hud(
    happening: str,
    readout: Iterable[str],
    next_steps: Iterable[str],
    status: str = "INFO",
) -> str:
    w = _bar_width()
    rule = "\u2501" * max(12, w - 24)
    sep = "\u2523" + ("\u2501" * (w - 1))
    lines = [
        f"\u250f\u2501\u2501 {BRAND_TAG} {rule}",
        f"\u2503 \u25b6 WHAT'S HAPPENING [{status}]",
    ]
    lines.extend(_emit_wrapped("\u2503   ", happening, w))
    lines.append(sep)
    lines.append("\u2503 \U0001f4ca LIVE READOUT")
    for item in readout:
        lines.extend(_emit_wrapped("\u2503   ", item, w))
    lines.append(sep)
    lines.append("\u2503 \U0001f3af EXPECTED RESPONSE / NEXT MOVE")
    for step in next_steps:
        lines.extend(_emit_wrapped("\u2503   ", step, w))
    lines.append(f"\u2517{rule} {BRAND_TAG} \u2501\u2501")
    return "\n".join(lines)


def render_hud(
    happening: str,
    readout: Iterable[str],
    next_steps: Iterable[str],
    status: str = "INFO",
    reset_top: bool = True,
) -> None:
    if reset_top and sys.stdout.isatty():
        sys.stdout.write("\x1b[2J\x1b[H")
        sys.stdout.flush()
    print(format_hud(happening, readout, next_steps, status=status), flush=True)


def extract_code_refs(messages: Iterable[str], max_items: int = 3) -> list[tuple[Path, int | None]]:
    refs: list[tuple[Path, int | None]] = []
    seen: set[tuple[str, int | None]] = set()
    py_tb_re = re.compile(r'File "([^"]+)", line (\d+)')
    file_line_re = re.compile(r"([A-Za-z0-9_./-]+\.(?:py|html|js|mjs|gs|css|json|sh)):(\d+)")
    bare_file_re = re.compile(r"([A-Za-z0-9_./-]+\.(?:py|html|js|mjs|gs|css|json|sh))\b")

    def _add(raw_path: str, line_no: int | None) -> None:
        p = Path(raw_path)
        if not p.exists() or not p.is_file():
            return
        key = (str(p.resolve()), line_no)
        if key in seen:
            return
        seen.add(key)
        refs.append((p, line_no))

    for msg in messages:
        text = str(msg)
        for fp, ln in py_tb_re.findall(text):
            _add(fp, int(ln))
        for fp, ln in file_line_re.findall(text):
            _add(fp, int(ln))
        for fp in bare_file_re.findall(text):
            if not any(r[0].as_posix().endswith(fp) for r in refs):
                _add(fp, None)
        if len(refs) >= max_items:
            break
    return refs[:max_items]


def render_code_context(messages: Iterable[str], radius: int = 3, max_items: int = 3) -> None:
    refs = extract_code_refs(messages, max_items=max_items)
    if not refs:
        return
    w = _bar_width()
    print(f"\n\u250f\u2501 CODE CONTEXT (RED INSPECTOR) {'\u2501' * max(6, w - 34)}")
    for path, line_no in refs:
        try:
            src_lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        if not src_lines:
            continue
        if line_no is None:
            start, end = 1, min(len(src_lines), 8)
            label = f"{path} (top {end} lines)"
        else:
            start = max(1, line_no - radius)
            end = min(len(src_lines), line_no + radius)
            label = f"{path}:{line_no}"
        print(f"\u2503 FILE: {label}")
        max_code = max(24, w - 12)
        for idx in range(start, end + 1):
            marker = ">>>" if (line_no is not None and idx == line_no) else "   "
            snippet = src_lines[idx - 1].replace("\t", "  ")[:max_code]
            print(f"\u2503 {marker} {idx:>4}: {snippet}")
    print(f"\u2517{'\u2501' * (w - 1)}")


def render_gate_hud(
    branch: str,
    mode: str,
    file_count: int,
    status: str,
    elapsed_ms: float,
    receipt_hash: str,
    failures_list: list[str],
    warn_count: int,
) -> None:
    readout = [
        f"Files Locked : {file_count} | Fail={len(failures_list)} | Warn={warn_count}",
        f"Elapsed      : {elapsed_ms:.1f}ms | Receipt={str(receipt_hash)[:16]}",
        "Spiral Scope : F1 Inline JS + F2 Sheets Lock-In + F14 CTA/Leak Guard",
    ]
    if status != "GREEN":
        for fmsg in failures_list[:6]:
            readout.append(f"FAIL: {str(fmsg)}")
    has_staged = subprocess.run(
        ["git", "diff", "--cached", "--quiet"], check=False
    ).returncode != 0
    if status == "GREEN":
        msg = (
            f"Gate GREEN on {branch}. Ready to commit staged build."
            if has_staged
            else f"Gate GREEN on {branch}. Working tree clean / synced."
        )
        next_steps = [msg]
    else:
        next_steps = ["Gate RED. Inspect CODE CONTEXT below, fix, and re-run wolf-gate --mode staged."]
    render_hud(
        happening=f"Federation Gate {status} | branch={branch} | mode={mode}",
        readout=readout,
        next_steps=next_steps,
        status=status,
        reset_top=True,
    )
    if status != "GREEN":
        render_code_context(failures_list, radius=3, max_items=3)


def main() -> int:
    p = argparse.ArgumentParser(description="Render W.O.L.F. boxed emoji HUD")
    p.add_argument("--status", default="INFO")
    p.add_argument("--happening", required=True)
    p.add_argument("--readout", action="append", default=[])
    p.add_argument("--next", dest="next_steps", action="append", default=[])
    p.add_argument("--no-clear", action="store_true", help="Do not reset cursor to top")
    args = p.parse_args()
    render_hud(
        args.happening,
        args.readout or ["No readout items provided"],
        args.next_steps or ["Awaiting operator directive"],
        status=args.status,
        reset_top=not args.no_clear,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
