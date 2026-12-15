#!/usr/bin/env python3
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def inspect_file(path: Path, pattern: re.Pattern, ctx: int) -> int:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return 0
    hits = [i for i, line in enumerate(lines, 1) if pattern.search(line)]
    if not hits:
        return 0
    rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    for line_no in hits:
        start = max(1, line_no - ctx)
        end = min(len(lines), line_no + ctx)
        print(f"=== {rel}:{line_no} (context lines {start}-{end} of {len(lines)}) ===")
        for cur in range(start, end + 1):
            marker = ">>>" if cur == line_no else "   "
            print(f"  {marker} {cur:>4} | {lines[cur - 1]}")
    return len(hits)

def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit("Usage: python3 tools/wolf_line_inspect.py <file_or_dir> <pattern> [context_lines]")
    target = Path(sys.argv[1]).resolve()
    pat = re.compile(sys.argv[2], re.IGNORECASE)
    ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    files = [target] if target.is_file() else sorted(p for p in target.rglob("*") if p.is_file() and ".git" not in p.parts)
    total = sum(inspect_file(f, pat, ctx) for f in files)
    if total == 0:
        print(f"[INFO] 0 matches for '{sys.argv[2]}' in {sys.argv[1]}")

if __name__ == "__main__":
    main()
