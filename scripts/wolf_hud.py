#!/usr/bin/env python3
"""W.O.L.F. Citadel Reusable Left-Rail Emoji HUD (tmux/Termux top-reset)."""
from __future__ import annotations

import argparse
import shutil
import sys
import textwrap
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
