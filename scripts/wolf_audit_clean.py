#!/usr/bin/env python3
import json
import pathlib
import re
import sys

ROOT = pathlib.Path.home() / "git_prod" / "Zeus"
SCRIPTS_DIR = ROOT / "scripts"
SKIP_DIRS = {".git", "node_modules", "dist", "__pycache__"}

def list_signature_files() -> list[pathlib.Path]:
    hits = []
    for path in sorted(SCRIPTS_DIR.rglob("*.py")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "SIGNATURE" in text or "signature" in text:
            hits.append(path)
    return hits

def unescape_obj(obj):
    if isinstance(obj, str) and "\\u" in obj:
        try:
            return obj.encode("utf-8").decode("unicode_escape")
        except UnicodeDecodeError:
            return obj
    if isinstance(obj, list):
        return [unescape_obj(item) for item in obj]
    if isinstance(obj, dict):
        return {k: unescape_obj(v) for k, v in obj.items()}
    return obj

def audit_manifest(manifest_path: pathlib.Path) -> None:
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    cleaned = unescape_obj(raw)
    out_path = manifest_path.with_name("roster_manifest.cleaned.json")
    out_path.write_text(json.dumps(cleaned, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    has_escaped_surrogates = bool(re.search(r"\\u[dD][89a-fA-F][0-9a-fA-F]{2}", json.dumps(cleaned)))
    print(f"MANIFEST_OK path={manifest_path} cleaned={out_path.name} escaped_surrogates={has_escaped_surrogates}")

def main() -> int:
    sig_files = list_signature_files()
    print(f"SIGNATURE_FILES count={len(sig_files)}")
    for p in sig_files:
        print(f"  {p.relative_to(ROOT)}")

    manifests = sorted(ROOT.rglob("roster_manifest.json"))
    if not manifests:
        print("MANIFEST_MISSING", file=sys.stderr)
        return 1
    for m in manifests:
        audit_manifest(m)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
