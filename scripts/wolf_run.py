#!/usr/bin/env python3
"""W.O.L.F. Universal HUD Runner — wraps any command with top-reset HUD & RED code context."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import time
from pathlib import Path


def _load_hud():
    hud_path = Path(__file__).resolve().parent / "wolf_hud.py"
    spec = importlib.util.spec_from_file_location("wolf_hud", str(hud_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _parse_args(argv: list[str]) -> tuple[str, list[str]]:
    if not argv:
        return ("", [])
    if "--" in argv:
        idx = argv.index("--")
        label = " ".join(argv[:idx]).strip()
        cmd = argv[idx + 1 :]
        return (label or " ".join(cmd), cmd)
    return (" ".join(argv), argv)


def main() -> int:
    label, cmd = _parse_args(sys.argv[1:])
    if not cmd:
        print("Usage: wolf-run [Label --] <command ...>", file=sys.stderr)
        return 2

    hud = _load_hud()
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    log_dir = Path.home() / "wolf_staging_warehouse"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "last_run.log"
    combined = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    log_file.write_text(
        f"$ {' '.join(cmd)}\nexit={proc.returncode} elapsed_ms={elapsed_ms:.1f}\n---\n{combined}\n",
        encoding="utf-8",
    )

    lines = [ln.strip() for ln in combined.splitlines() if ln.strip()]
    status = "GREEN" if proc.returncode == 0 else "RED"
    readout = [
        f"Command : {' '.join(cmd)[:56]}",
        f"Result  : exit={proc.returncode} | {elapsed_ms:.1f}ms | Log={log_file.name}",
    ]
    tail = lines[-5:] if lines else ["(no console output)"]
    for ln in tail:
        readout.append(ln[:66])

    next_steps = (
        ["Command cleared GREEN. Full log saved in ~/wolf_staging_warehouse/last_run.log."]
        if proc.returncode == 0
        else ["Command failed RED. Inspect CODE CONTEXT below or ~/wolf_staging_warehouse/last_run.log."]
    )

    hud.render_hud(
        happening=label,
        readout=readout,
        next_steps=next_steps,
        status=status,
        reset_top=True,
    )
    if proc.returncode != 0:
        hud.render_code_context(lines[-25:], radius=3, max_items=3)

    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
