#!/usr/bin/env python3
"""Load-balanced W.O.L.F. Fibonacci Gate with F0 step-back, auto-loopback, and chained receipts."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

FIB_ORDER = ["F0", "F1", "F2", "F3", "F5", "F8", "F13"]
MAX_UNTRACKED_SCAN_BYTES = 1_048_576  # 1 MiB guard for binary/large assets in Termux

DEFAULT_CONFIG: dict[str, Any] = {
    "version": "2.1.0-spiral",
    "protected_branches": ["main", "master"],
    "receipt_log": ".wolf_fib_receipts.jsonl",
    "zodiac_registry_path": "~/wolf_aeries/zodiac_registry.json",
    "manifest_path": "manifests/resources_manifest.json",
    "manifest_min_records": 50,
    "tiers": {
        "F0": ["anchor", "branch", "charter", "loopback_detect"],
        "F1": ["syntax", "diff_scope"],
        "F2": ["contracts", "sheets_lock"],
        "F3": ["diff_guard"],
        "F5": ["lanes"],
        "F8": ["manifest_50_state"],
        "F13": ["release_readiness", "receipt_chain"],
    },
    "default_mode_tiers": {
        "anchor": ["F0"],
        "staged": ["F0", "F1", "F3"],
        "push": ["F0", "F1", "F2", "F3", "F5"],
        "release": ["F0", "F1", "F2", "F3", "F5", "F8", "F13"],
    },
    "lanes": {
        "memorial": ["memorial.html"],
        "dj": ["apps/dj/index.html"],
        "vector-arena": ["apps/vector-arena/index.html"],
        "sky_sentinel": ["apps/sky_sentinel/index.html"],
    },
    "f2_lock_markers": ["TODO_LOCK_SHEET"],
    "f3_token_severity": "warn",
    "diff_guard_ignore_files": [
        "config/wolf_fib_gate.json",
        "scripts/wolf_fib_gate_guard.py",
    ],
    "diff_guard_patterns": [
        r"AKIA[0-9A-Z]{16}",
        r"AIza[0-9A-Za-z\-_]{35}",
        r"AGE-SECRET-KEY-1[0-9A-Z]{58}",
        r"gh[pousr]_[A-Za-z0-9_]{36,}",
        r"-----BEGIN (RSA|EC|OPENSSH|DSA|PGP|PRIVATE) KEY-----",
    ],
    "f3_excluded_name_tokens": [],
    "signature": "wolf_fib_gate_v2.1",
}


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    out = json.loads(json.dumps(base))
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def run_cmd(args: list[str], cwd: Path, *, strip: bool = True) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            args,
            cwd=str(cwd),
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            check=False,
        )
    except FileNotFoundError as exc:
        return 127, "", str(exc)
    out = proc.stdout.strip() if strip else proc.stdout
    err = proc.stderr.strip() if strip else proc.stderr
    return proc.returncode, out, err


def resolve_repo_root() -> tuple[Path, bool]:
    rc, out, _ = run_cmd(["git", "rev-parse", "--show-toplevel"], Path.cwd())
    if rc == 0 and out:
        return Path(out), True
    return Path.cwd(), False


def load_config(repo_root: Path, cfg_path: Path | None) -> dict[str, Any]:
    merged = json.loads(json.dumps(DEFAULT_CONFIG))
    path = cfg_path or (repo_root / "config" / "wolf_fib_gate.json")
    if not path.exists():
        return merged
    user_cfg = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(user_cfg, dict):
        return deep_merge(merged, user_cfg)
    return merged


def get_branch(repo_root: Path) -> str:
    rc, out, _ = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], repo_root)
    if rc == 0 and out:
        return out
    rc2, sym, _ = run_cmd(["git", "symbolic-ref", "--short", "HEAD"], repo_root)
    return sym if (rc2 == 0 and sym) else "detached"


def get_head_sha(repo_root: Path) -> str:
    rc, out, _ = run_cmd(["git", "rev-parse", "--verify", "HEAD"], repo_root)
    return out if (rc == 0 and out) else "UNBORN"


def is_ancestor(repo_root: Path, old_sha: str, new_sha: str) -> bool:
    if not old_sha or not new_sha or old_sha == "UNBORN" or new_sha == "UNBORN":
        return True
    if old_sha == new_sha:
        return True
    rc, _, _ = run_cmd(["git", "merge-base", "--is-ancestor", old_sha, new_sha], repo_root)
    return rc == 0


def resolve_diff_base(repo_root: Path, branch: str, explicit_base: str | None) -> str | None:
    if explicit_base:
        rc, _, _ = run_cmd(["git", "rev-parse", "--verify", explicit_base], repo_root)
        return explicit_base if rc == 0 else None
    rc, upstream, _ = run_cmd(
        ["git", "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"],
        repo_root,
    )
    if rc == 0 and upstream:
        return upstream
    candidates = ["origin/main", "origin/master"]
    if branch not in {"main", "master"}:
        candidates.extend(["main", "master"])
    candidates.append("HEAD~1")
    for ref in candidates:
        rc, _, _ = run_cmd(["git", "rev-parse", "--verify", ref], repo_root)
        if rc == 0:
            return ref
    return None


def get_untracked_files(repo_root: Path) -> list[str]:
    rc, out, _ = run_cmd(["git", "ls-files", "--others", "--exclude-standard"], repo_root)
    if rc != 0 or not out:
        return []
    return sorted({line.strip() for line in out.splitlines() if line.strip()})


def get_changed_files(
    repo_root: Path, mode: str, head: str, diff_base: str | None
) -> tuple[list[str], list[str]]:
    files: set[str] = set()
    untracked: list[str] = []
    if mode == "staged":
        rc, out, _ = run_cmd(["git", "diff", "--cached", "--name-only"], repo_root)
        if rc == 0:
            files.update(ln.strip() for ln in out.splitlines() if ln.strip())
    elif mode == "anchor":
        if head != "UNBORN":
            rc, out, _ = run_cmd(["git", "diff", "--name-only", "HEAD"], repo_root)
            if rc == 0:
                files.update(ln.strip() for ln in out.splitlines() if ln.strip())
        else:
            for extra in (["--cached"], []):
                rc, out, _ = run_cmd(["git", "diff", *extra, "--name-only"], repo_root)
                if rc == 0:
                    files.update(ln.strip() for ln in out.splitlines() if ln.strip())
        untracked = get_untracked_files(repo_root)
        files.update(untracked)
    else:
        if diff_base:
            rc, out, _ = run_cmd(["git", "diff", "--name-only", f"{diff_base}...HEAD"], repo_root)
            if rc == 0:
                files.update(ln.strip() for ln in out.splitlines() if ln.strip())
        elif head != "UNBORN":
            rc, out, _ = run_cmd(
                ["git", "diff-tree", "--no-commit-id", "--name-only", "-r", "--root", "HEAD"],
                repo_root,
            )
            if rc == 0:
                files.update(ln.strip() for ln in out.splitlines() if ln.strip())
    return sorted(files), untracked


def parse_unified_added_lines(diff_text: str) -> list[tuple[str, int, str]]:
    added: list[tuple[str, int, str]] = []
    current_file = ""
    line_no = 0
    hunk_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:].strip()
        elif line.startswith("+++ /dev/null"):
            current_file = ""
        elif line.startswith("@@ "):
            m = hunk_re.match(line)
            if m:
                line_no = int(m.group(1))
        elif line.startswith("+") and not line.startswith("+++"):
            if current_file:
                added.append((current_file, line_no, line[1:]))
            line_no += 1
    return added


def get_added_diff_lines(
    repo_root: Path,
    mode: str,
    head: str,
    diff_base: str | None,
    untracked: list[str],
) -> tuple[list[tuple[str, int, str]], str]:
    raw_chunks: list[str] = []
    if mode == "staged":
        rc, out, _ = run_cmd(["git", "diff", "--cached", "-U0", "--no-color"], repo_root, strip=False)
        if rc == 0 and out:
            raw_chunks.append(out)
    elif mode == "anchor":
        if head != "UNBORN":
            rc, out, _ = run_cmd(["git", "diff", "-U0", "--no-color", "HEAD"], repo_root, strip=False)
            if rc == 0 and out:
                raw_chunks.append(out)
        else:
            for extra in (["--cached"], []):
                rc, out, _ = run_cmd(["git", "diff", *extra, "-U0", "--no-color"], repo_root, strip=False)
                if rc == 0 and out:
                    raw_chunks.append(out)
    else:
        if diff_base:
            rc, out, _ = run_cmd(
                ["git", "diff", "-U0", "--no-color", f"{diff_base}...HEAD"],
                repo_root,
                strip=False,
            )
            if rc == 0 and out:
                raw_chunks.append(out)
        elif head != "UNBORN":
            rc, out, _ = run_cmd(
                ["git", "show", "--format=", "-U0", "--no-color", "HEAD"],
                repo_root,
                strip=False,
            )
            if rc == 0 and out:
                raw_chunks.append(out)

    combined_diff = "\n".join(raw_chunks)
    added = parse_unified_added_lines(combined_diff)
    if mode == "anchor" and untracked:
        for rel in untracked:
            p = repo_root / rel
            if not p.is_file():
                continue
            try:
                if p.stat().st_size > MAX_UNTRACKED_SCAN_BYTES:
                    continue
                raw_bytes = p.read_bytes()
            except OSError:
                continue
            if b"\x00" in raw_bytes[:8192]:
                continue
            text = raw_bytes.decode("utf-8", errors="ignore")
            for idx, ln in enumerate(text.splitlines(), start=1):
                added.append((rel, idx, ln))
    return added, combined_diff


def read_scoped_text(repo_root: Path, rel: str, mode: str) -> tuple[str | None, bool]:
    if mode == "staged":
        rc, out, _ = run_cmd(["git", "show", f":{rel}"], repo_root, strip=False)
        if rc == 0:
            return out, True
        return None, False
    if mode in {"push", "release"}:
        rc, out, _ = run_cmd(["git", "show", f"HEAD:{rel}"], repo_root, strip=False)
        if rc == 0:
            return out, True
        return None, False
    p = repo_root / rel
    if not p.is_file():
        return None, False
    try:
        return p.read_text(encoding="utf-8"), True
    except UnicodeDecodeError:
        return p.read_text(encoding="utf-8", errors="ignore"), True
    except OSError:
        return None, False


def canonical_record_digest(record: dict[str, Any], prev_chain_hash: str | None) -> str:
    material = {k: v for k, v in record.items() if k != "chain_hash"}
    body = json.dumps(material, sort_keys=True, separators=(",", ":"))
    seed = f"{prev_chain_hash or 'GENESIS'}:{body}"
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]


def load_last_receipt(receipt_path: Path) -> dict[str, Any] | None:
    if not receipt_path.exists():
        return None
    lines = [
        ln.strip()
        for ln in receipt_path.read_text(encoding="utf-8", errors="replace").splitlines()
        if ln.strip()
    ]
    for raw in reversed(lines):
        try:
            obj = json.loads(raw)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    return None


def verify_receipt_chain(receipt_path: Path) -> tuple[bool, int, int, list[str]]:
    if not receipt_path.exists():
        return True, 0, 0, ["Receipt log not yet initialized"]
    lines = [
        ln.strip()
        for ln in receipt_path.read_text(encoding="utf-8", errors="replace").splitlines()
        if ln.strip()
    ]
    verified = 0
    legacy = 0
    errors: list[str] = []
    expected_prev_hash: str | None = None
    for idx, raw in enumerate(lines, start=1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"line {idx}: corrupt JSON ({exc})")
            continue
        if not isinstance(rec, dict):
            errors.append(f"line {idx}: non-object entry")
            continue
        if "chain_hash" not in rec:
            legacy += 1
            expected_prev_hash = None
            continue
        recorded_prev = rec.get("prev_chain_hash")
        if expected_prev_hash is not None and recorded_prev != expected_prev_hash:
            errors.append(
                f"line {idx}: prev_chain_hash mismatch (expected {expected_prev_hash}, got {recorded_prev})"
            )
        recomputed = canonical_record_digest(rec, recorded_prev)
        if rec.get("chain_hash") != recomputed:
            errors.append(
                f"line {idx}: chain_hash tampered (expected {recomputed}, got {rec.get('chain_hash')})"
            )
        else:
            verified += 1
        expected_prev_hash = rec.get("chain_hash")
    return len(errors) == 0, verified, legacy, errors


def compute_anchor(
    repo_root: Path,
    mode: str,
    branch: str,
    head: str,
    files: list[str],
    combined_diff: str,
    untracked: list[str],
) -> str:
    hasher = hashlib.sha256()
    if mode == "staged":
        rc, tree_sha, _ = run_cmd(["git", "write-tree"], repo_root)
        hasher.update((tree_sha if rc == 0 else combined_diff).encode("utf-8"))
    elif mode in {"push", "release"}:
        hasher.update(head.encode("utf-8"))
        hasher.update(combined_diff.encode("utf-8"))
    else:
        hasher.update(combined_diff.encode("utf-8"))
        for rel in untracked:
            p = repo_root / rel
            if p.is_file():
                try:
                    hasher.update(rel.encode("utf-8"))
                    hasher.update(p.read_bytes())
                except OSError:
                    pass
    payload = json.dumps(
        {
            "mode": mode,
            "branch": branch,
            "head": head,
            "files": files,
            "content_digest": hasher.hexdigest()[:16],
        },
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def check_f0(
    repo_root: Path,
    in_git_repo: bool,
    branch: str,
    cfg: dict[str, Any],
    files: list[str],
    diff_base: str | None,
    mode: str,
    loopback_reason: str | None,
) -> tuple[int, int, list[str]]:
    fails = warns = 0
    notes: list[str] = []
    if not in_git_repo:
        return 1, 0, ["F0: current directory is not inside a Git work tree"]
    protected = set(cfg.get("protected_branches", ["main", "master"]))
    if branch in protected:
        fails += 1
        notes.append(f"F0: protected branch '{branch}' disallowed for direct gate run")
    else:
        notes.append(f"F0: branch '{branch}' OK")
    receipt_name = cfg.get("receipt_log", ".wolf_fib_receipts.jsonl")
    rc_ign, _, _ = run_cmd(["git", "check-ignore", "-q", receipt_name], repo_root)
    if rc_ign != 0:
        warns += 1
        notes.append(f"F0: '{receipt_name}' is not in .gitignore (warn)")
    reg_raw = cfg.get("zodiac_registry_path", "~/wolf_aeries/zodiac_registry.json")
    registry = Path(reg_raw).expanduser()
    if registry.exists():
        try:
            json.loads(registry.read_text(encoding="utf-8"))
            notes.append(f"F0: zodiac_registry.json present and valid ({registry})")
        except Exception as exc:
            warns += 1
            notes.append(f"F0: zodiac_registry.json invalid JSON ({exc})")
    else:
        warns += 1
        notes.append(f"F0: zodiac_registry.json not found at {registry} (warn)")
    if mode in {"push", "release"}:
        notes.append(f"F0: diff base={diff_base or 'ROOT_COMMIT'}")
    if loopback_reason:
        notes.append(f"F0: loopback active (reason={loopback_reason})")
    notes.append(f"F0: scoped files={len(files)}")
    return fails, warns, notes


def check_js_syntax(repo_root: Path, rel: str, content: str, mode: str) -> tuple[int, int, str | None]:
    node_bin = shutil.which("node")
    if not node_bin:
        return 0, 1, f"F1: 'node' not found on PATH; skipped JS check for {rel}"
    suffix = Path(rel).suffix or ".js"
    if mode == "anchor":
        target = repo_root / rel
        rc, _, err = run_cmd([node_bin, "--check", str(target)], repo_root)
    else:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=suffix, encoding="utf-8", delete=True
        ) as tmp:
            tmp.write(content)
            tmp.flush()
            rc, _, err = run_cmd([node_bin, "--check", tmp.name], repo_root)
    if rc != 0:
        return 1, 0, f"F1: JS syntax error in {rel}: {err}"
    return 0, 0, None


def check_f1(repo_root: Path, files: list[str], mode: str) -> tuple[int, int, list[str]]:
    fails = warns = 0
    notes: list[str] = []
    checked = 0
    for rel in files:
        suffix = Path(rel).suffix.lower()
        if suffix not in {".json", ".js", ".mjs", ".cjs", ".py"}:
            continue
        content, exists = read_scoped_text(repo_root, rel, mode)
        if not exists or content is None:
            continue
        checked += 1
        if suffix == ".json":
            try:
                json.loads(content)
            except Exception as exc:
                fails += 1
                notes.append(f"F1: JSON parse error in {rel}: {exc}")
        elif suffix in {".js", ".mjs", ".cjs"}:
            f, w, msg = check_js_syntax(repo_root, rel, content, mode)
            fails += f
            warns += w
            if msg:
                notes.append(msg)
        elif suffix == ".py":
            try:
                compile(content, rel, "exec")
            except (SyntaxError, ValueError) as exc:
                fails += 1
                notes.append(f"F1: Python syntax error in {rel}: {exc}")
    if not notes:
        notes.append(f"F1: syntax check clean ({checked} code/config files in {mode} scope)")
    return fails, warns, notes


def check_f2(repo_root: Path, cfg: dict[str, Any], files: list[str], mode: str) -> tuple[int, int, list[str]]:
    warns = 0
    notes: list[str] = []
    ignore_files = set(cfg.get("diff_guard_ignore_files", []))
    markers = [m for m in cfg.get("f2_lock_markers", ["TODO_LOCK_SHEET"]) if m]
    tracked_targets = [
        f
        for f in files
        if f.endswith((".html", ".js", ".mjs", ".ts", ".py", ".json")) and f not in ignore_files
    ]
    if not tracked_targets:
        return 0, 0, ["F2: no contract-bearing files in diff (skipped)"]
    for rel in tracked_targets:
        txt, exists = read_scoped_text(repo_root, rel, mode)
        if not exists or txt is None:
            continue
        for marker in markers:
            if marker in txt:
                warns += 1
                notes.append(f"F2: unresolved lock marker '{marker}' in {rel}")
    if not notes:
        notes.append(f"F2: contract slice OK ({len(tracked_targets)} files)")
    return 0, warns, notes


def check_f3(cfg: dict[str, Any], added: list[tuple[str, int, str]]) -> tuple[int, int, list[str]]:
    fails = warns = 0
    notes: list[str] = []
    ignore_files = set(cfg.get("diff_guard_ignore_files", []))
    filtered = [(rel, ln, text) for rel, ln, text in added if rel not in ignore_files]
    if not filtered:
        return 0, 0, ["F3: no added diff lines to guard"]
    patterns: list[tuple[str, re.Pattern[str]]] = []
    for raw_pat in cfg.get("diff_guard_patterns", []):
        try:
            patterns.append((raw_pat, re.compile(raw_pat)))
        except re.error as exc:
            warns += 1
            notes.append(f"F3: invalid regex in config '{raw_pat}': {exc}")
    tokens = [t.lower() for t in cfg.get("f3_excluded_name_tokens", []) if t]
    token_fails = cfg.get("f3_token_severity", "warn").lower() == "fail"
    for rel, line_no, line in filtered:
        for _, pat in patterns:
            if pat.search(line):
                fails += 1
                notes.append(f"F3: secret/key pattern match in +{rel}:{line_no}")
        low = line.lower()
        for tok in tokens:
            if tok in low:
                if token_fails:
                    fails += 1
                else:
                    warns += 1
                notes.append(f"F3: guarded name token '{tok}' in +{rel}:{line_no}")
    if not notes:
        notes.append(f"F3: diff-scoped guard clean ({len(filtered)} added lines)")
    return fails, warns, notes


def check_f5_lanes(
    repo_root: Path,
    cfg: dict[str, Any],
    files: list[str],
    requested_lanes: list[str] | None,
) -> tuple[int, int, list[str]]:
    fails = warns = 0
    notes: list[str] = []
    lanes: dict[str, list[str]] = cfg.get("lanes", {})
    selected = (
        requested_lanes
        if requested_lanes
        else [name for name, members in lanes.items() if any(m in files for m in members)]
    )
    if not selected:
        return 0, 0, ["F5: no surface lanes touched in diff"]
    for lane in selected:
        if lane not in lanes:
            warns += 1
            notes.append(f"F5[{lane}]: unknown lane name (defined: {', '.join(sorted(lanes))})")
            continue
        members = lanes[lane]
        missing = [m for m in members if not (repo_root / m).is_file()]
        empty = [m for m in members if (repo_root / m).is_file() and (repo_root / m).stat().st_size == 0]
        if missing:
            warns += 1
            notes.append(f"F5[{lane}]: missing expected files {missing}")
        elif empty:
            warns += 1
            notes.append(f"F5[{lane}]: empty lane files {empty}")
        else:
            notes.append(f"F5[{lane}]: OK ({len(members)} file(s) verified)")
    return fails, warns, notes


def check_f8_manifest(repo_root: Path, cfg: dict[str, Any]) -> tuple[int, int, list[str]]:
    warns = 0
    notes: list[str] = []
    manifest_rel = cfg.get("manifest_path", "manifests/resources_manifest.json")
    min_records = int(cfg.get("manifest_min_records", 50))
    manifest = repo_root / manifest_rel
    if not manifest.exists():
        warns += 1
        notes.append(f"F8: {manifest_rel} missing (50-state gate pending)")
        return 0, warns, notes
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
        records = data if isinstance(data, list) else data.get("records", [])
        if not isinstance(records, list):
            raise ValueError("manifest records must be a JSON list")
        count = len(records)
        if count < min_records:
            warns += 1
            notes.append(f"F8: manifest records={count} (below {min_records}-state threshold)")
        else:
            notes.append(f"F8: manifest records={count} OK")
    except Exception as exc:
        warns += 1
        notes.append(f"F8: manifest parse warning: {exc}")
    return 0, warns, notes


def check_f13_release(repo_root: Path, cfg: dict[str, Any], receipt_path: Path) -> tuple[int, int, list[str]]:
    fails = warns = 0
    notes: list[str] = []
    rc, status_out, _ = run_cmd(["git", "status", "--porcelain"], repo_root)
    if rc == 0 and status_out:
        dirty_count = len([ln for ln in status_out.splitlines() if ln.strip()])
        warns += 1
        notes.append(f"F13: working tree has {dirty_count} uncommitted/untracked item(s)")
    else:
        notes.append("F13: working tree clean")
    ok, verified, legacy, chain_errors = verify_receipt_chain(receipt_path)
    if not ok:
        fails += len(chain_errors)
        for err in chain_errors[:5]:
            notes.append(f"F13: receipt chain error - {err}")
    else:
        notes.append(f"F13: receipt chain intact (verified={verified}, legacy={legacy})")
    manifest_rel = cfg.get("manifest_path", "manifests/resources_manifest.json")
    if not (repo_root / manifest_rel).is_file():
        warns += 1
        notes.append(f"F13: release manifest '{manifest_rel}' not yet present")
    else:
        notes.append(f"F13: release manifest present (version={cfg.get('version', 'unknown')})")
    return fails, warns, notes


def expand_tiers(
    cfg: dict[str, Any], mode: str, tiers_arg: str | None, step_back: int
) -> tuple[list[str], list[str]]:
    unknown: list[str] = []
    if tiers_arg:
        raw = [t.strip().upper() for t in tiers_arg.split(",") if t.strip()]
        unknown = [t for t in raw if t not in FIB_ORDER]
    else:
        raw = list(cfg.get("default_mode_tiers", {}).get(mode, ["F0", "F1", "F3"]))
    ordered = [t for t in FIB_ORDER if t in set(raw)]
    if not ordered:
        ordered = ["F0", "F1"]
    retreat = max(0, step_back)
    if retreat > 0 and ordered[0] in FIB_ORDER:
        start_idx = FIB_ORDER.index(ordered[0])
        idx = max(0, start_idx - retreat)
        prefix = [t for t in FIB_ORDER[idx:start_idx] if t not in ordered]
        ordered = prefix + ordered
    return ordered, unknown


def main() -> int:
    parser = argparse.ArgumentParser(description="W.O.L.F. load-balanced Fibonacci gate")
    parser.add_argument("--mode", choices=["anchor", "staged", "push", "release"], default="staged")
    parser.add_argument("--tiers", default="", help="Comma-separated override, e.g. F0,F1,F3")
    parser.add_argument("--lanes", default="", help="Comma-separated F5 lanes to check")
    parser.add_argument("--base", default="", help="Explicit Git base ref for push/release diffs")
    parser.add_argument("--step-back", type=int, default=0, help="Retreat N rungs before starting")
    parser.add_argument("--loopback", action="store_true", help="Mark run as post-rebase/amend loopback")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    parser.add_argument("--verify-chain", action="store_true", help="Verify receipt hash chain and exit")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary")
    parser.add_argument("--config", type=Path, default=None)
    args = parser.parse_args()

    t0 = time.monotonic()
    repo_root, in_git_repo = resolve_repo_root()
    cfg = load_config(repo_root, args.config)
    receipt_path = repo_root / cfg.get("receipt_log", ".wolf_fib_receipts.jsonl")

    if args.verify_chain:
        ok, verified, legacy, errors = verify_receipt_chain(receipt_path)
        payload = {
            "chain_ok": ok,
            "verified": verified,
            "legacy": legacy,
            "errors": errors,
            "receipt_log": str(receipt_path),
        }
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            state = "OK" if ok else "CORRUPT"
            print(f"[CHAIN:{state}] verified={verified} legacy={legacy} file={receipt_path}")
            for err in errors:
                print(f"  - {err}")
        return 0 if ok else 1

    prev = load_last_receipt(receipt_path)
    branch = get_branch(repo_root) if in_git_repo else "no-git"
    head = get_head_sha(repo_root) if in_git_repo else "NO_GIT"
    diff_base = (
        resolve_diff_base(repo_root, branch, args.base or None)
        if (in_git_repo and args.mode in {"push", "release"})
        else None
    )
    files, untracked = (
        get_changed_files(repo_root, args.mode, head, diff_base) if in_git_repo else ([], [])
    )
    added_lines, combined_diff = (
        get_added_diff_lines(repo_root, args.mode, head, diff_base, untracked)
        if in_git_repo
        else ([], "")
    )
    anchor = compute_anchor(repo_root, args.mode, branch, head, files, combined_diff, untracked)
    tiers, unknown_tiers = expand_tiers(cfg, args.mode, args.tiers or None, args.step_back)
    requested_lanes = [x.strip() for x in args.lanes.split(",") if x.strip()] or None

    prev_id = prev.get("receipt") if isinstance(prev, dict) else None
    prev_chain_hash = prev.get("chain_hash") if isinstance(prev, dict) else None
    prev_head = prev.get("head") if isinstance(prev, dict) else None
    prev_branch = prev.get("branch") if isinstance(prev, dict) else None
    history_rewritten = (
        in_git_repo
        and isinstance(prev_head, str)
        and prev_branch == branch
        and prev_head not in {"", "UNBORN", "NO_GIT", head}
        and not is_ancestor(repo_root, prev_head, head)
    )
    loopback_reason: str | None = None
    if args.loopback:
        loopback_reason = "explicit"
    elif history_rewritten:
        loopback_reason = "history_rewrite"
    elif isinstance(prev, dict) and prev.get("status") == "RED":
        loopback_reason = "prior_red"
    step_back_from = prev_id if loopback_reason else None

    total_fails = total_warns = 0
    all_notes: list[str] = []
    if unknown_tiers:
        total_warns += len(unknown_tiers)
        all_notes.append(f"CONFIG: ignored unknown tier(s): {', '.join(unknown_tiers)}")

    for tier in tiers:
        if tier == "F0":
            f, w, n = check_f0(
                repo_root, in_git_repo, branch, cfg, files, diff_base, args.mode, loopback_reason
            )
        elif tier == "F1":
            f, w, n = check_f1(repo_root, files, args.mode)
        elif tier == "F2":
            f, w, n = check_f2(repo_root, cfg, files, args.mode)
        elif tier == "F3":
            f, w, n = check_f3(cfg, added_lines)
        elif tier == "F5":
            f, w, n = check_f5_lanes(repo_root, cfg, files, requested_lanes)
        elif tier == "F8":
            f, w, n = check_f8_manifest(repo_root, cfg)
        else:
            f, w, n = check_f13_release(repo_root, cfg, receipt_path)
        total_fails += f
        total_warns += w
        all_notes.extend(n)

        if f > 0 and tier in {"F0", "F1", "F2", "F3"}:
            rerun_tiers = "F0" if tier == "F0" else f"F0,{tier}"
            all_notes.append(
                f"LOOPBACK: halted at {tier} (fail={f}); patch and re-run --mode {args.mode} --tiers {rerun_tiers} --loopback"
            )
            break

    elapsed_ms = int((time.monotonic() - t0) * 1000)
    effective_fail = total_fails > 0 or (args.strict and total_warns > 0)
    status = "RED" if effective_fail else "GREEN"
    receipt_id = hashlib.sha256(
        f"{anchor}:{status}:{total_fails}:{total_warns}:{time.time_ns()}".encode("utf-8")
    ).hexdigest()[:16]

    record: dict[str, Any] = {
        "ts_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "receipt": receipt_id,
        "prev_receipt": prev_id,
        "prev_chain_hash": prev_chain_hash,
        "step_back_from": step_back_from,
        "loopback_reason": loopback_reason,
        "anchor": anchor,
        "head": head,
        "branch": branch,
        "mode": args.mode,
        "diff_base": diff_base,
        "tiers": tiers,
        "status": status,
        "strict": args.strict,
        "fail": total_fails,
        "warn": total_warns,
        "elapsed_ms": elapsed_ms,
        "files_count": len(files),
    }
    record["chain_hash"] = canonical_record_digest(record, prev_chain_hash)
    with receipt_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, separators=(",", ":")) + "\n")

    if args.json:
        output = {**record, "notes": all_notes, "signature": cfg.get("signature", "wolf_fib_gate_v2.1")}
        print(json.dumps(output, indent=2))
    else:
        print(
            f"[{status}] mode={args.mode} branch={branch} tiers={','.join(tiers)} "
            f"Fail={total_fails} Warn={total_warns} Elapsed={elapsed_ms}ms"
        )
        print(
            f"Receipt={receipt_id} Chain={record['chain_hash']} "
            f"Anchor={anchor} StepBackFrom={step_back_from or 'NONE'}"
        )
        for note in all_notes:
            print(f"  - {note}")
        print(cfg.get("signature", "wolf_fib_gate_v2.1"))
    return 1 if effective_fail else 0


if __name__ == "__main__":
    sys.exit(main())
