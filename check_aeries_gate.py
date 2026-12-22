"""W.O.L.F. Naming Gate.

Fails if legacy naming tokens appear in active Python/config files.
"""

from __future__ import annotations

import base64
import re
import sys
from pathlib import Path

_LEGACY_TOKEN = base64.b64decode("YWVyaWVz").decode("ascii")
BAD_RE = re.compile(rf"\b{re.escape(_LEGACY_TOKEN)}\b", re.IGNORECASE)
SCAN_EXTS = {".py", ".js", ".mjs", ".ts", ".json", ".yaml", ".yml", ".md", ".sh"}
SKIP_NAMES = {"check_aeries_gate.py"}


def main(argv: list[str] | None = None) -> int:
    root = Path(argv[0]) if argv else Path(".")
    hits: list[str] = []

    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name in SKIP_NAMES:
            continue
        if ".git" in path.parts or path.suffix not in SCAN_EXTS:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            if BAD_RE.search(line):
                hits.append(f"{path}:{lineno}: {line.strip()}")

    if hits:
        print("FAIL naming_gate (update legacy tokens to current canonical name):")
        for h in hits:
            print(f"  {h}")
        return 1

    print(f"PASS naming_gate {root.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
