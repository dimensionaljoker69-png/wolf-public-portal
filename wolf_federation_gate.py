#!/usr/bin/env python3
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
import argparse
import hashlib
import json
import os
import py_compile
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
GATE_REL = os.path.basename(__file__)
LEDGER_PATH = os.path.expanduser("~/.wolf_gate_ledger.jsonl")

CORE_ANCHORS = [
    "index.html",
    "help.html",
    "services.html",
    "memorial.html",
    "family_manifest.json",
    "resources_data.js",
]

FORBIDDEN_LEAK_RE = re.compile(
    r"(127\.0\.0\.1|localhost|:8097|:8098|\baeries\b|\bpermanence\.db\b|\[Insert|\[Add|\[Describe|\bTODO\b|\bFIXME\b)",
    re.I,
)
FORBIDDEN_NAME_RE = re.compile(
    r"\b(reavis|ayla|mother-shaffer|mother shaffer|justin)\b",
    re.I,
)
PRIVATE_KEY_RE = re.compile(
    r"BEGIN (?:OPENSSH |RSA |EC |PGP )?PRIVATE KEY|" + r"AGE-SECRET-" + r"KEY-",
)
POLLING_TIMER_RE = re.compile(r"setInterval\s*\([^,]+,\s*(\d+)\s*\)")
SCRIPT_BLOCK_RE = re.compile(r"<script([^>]*)>(.*?)</script>", re.S | re.I)
BACKUP_CLUTTER_RE = re.compile(r"(?:^|/)(?:.*_backup\.html|.*\.bak|old_site_dump(?:/.*)?)$", re.I)

NAME_GUARD_FILES = {
    "memorial.html",
    "eternal_flame_memorial.html",
    "family_manifest.json",
    "build_family_hall.py",
}
INTERNAL_SKIP_PREFIXES = ("scripts/", "cortex_gas/", "telemetry/", ".githooks/", ".github/")
SELF_SKIP_FILES = {GATE_REL}

failures = []
warnings = []
passes = 0


def log_pass(step, msg):
    global passes
    passes += 1
    print(f"  [PASS] [{step}] {msg}")


def log_warn(step, msg):
    print(f"  [WARN] [{step}] {msg}")
    warnings.append(f"[{step}] {msg}")


def log_fail(step, msg):
    print(f"  [FAIL] [{step}] {msg}")
    failures.append(f"[{step}] {msg}")


def sha256_file(rel_path):
    full = os.path.join(REPO_DIR, rel_path)
    h = hashlib.sha256()
    with open(full, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cmd(args):
    return subprocess.run(
        args,
        cwd=REPO_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def get_branch():
    return run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()


def get_head_short():
    return run_cmd(["git", "rev-parse", "--short", "HEAD"]).stdout.strip() or "unknown"


def get_staged_files():
    res = run_cmd(["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"])
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]


def get_all_tracked_auditable():
    res = run_cmd(["git", "ls-files"])
    exts = (".html", ".js", ".mjs", ".json", ".py")
    tracked = [
        line.strip()
        for line in res.stdout.splitlines()
        if line.strip().endswith(exts) and os.path.isfile(os.path.join(REPO_DIR, line.strip()))
    ]
    return tracked


def load_redirect_routes():
    routes = set()
    redir_file = os.path.join(REPO_DIR, "_redirects")
    if os.path.exists(redir_file):
        with open(redir_file, encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if parts and parts[0].startswith("/"):
                    routes.add(parts[0].rstrip("/") or "/")
    return routes


def line_number_at(content, offset):
    return content.count("\n", 0, offset) + 1


def write_permanence_receipt(branch, mode, gate_sha, elapsed_ms, status):
    prev_hash = "GENESIS"
    if os.path.isfile(LEDGER_PATH):
        try:
            with open(LEDGER_PATH, "r", encoding="utf-8") as f:
                lines = [ln.strip() for ln in f if ln.strip()]
            if lines:
                prev_hash = json.loads(lines[-1]).get("receipt_hash", "GENESIS")
        except Exception:
            prev_hash = "RECOVERY"

    payload = {
        "ts_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo": os.path.basename(REPO_DIR),
        "branch": branch,
        "head": get_head_short(),
        "mode": mode,
        "gate_sha256": gate_sha,
        "status": status,
        "passes": passes,
        "warnings": len(warnings),
        "failures": len(failures),
        "elapsed_ms": round(elapsed_ms, 1),
        "prev_hash": prev_hash,
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload["receipt_hash"] = hashlib.sha256(raw).hexdigest()

    os.makedirs(os.path.dirname(LEDGER_PATH), exist_ok=True)
    with open(LEDGER_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(payload, separators=(",", ":")) + "\n")
    try:
        os.chmod(LEDGER_PATH, 0o600)
    except OSError:
        pass
    return payload["receipt_hash"]


def main():
    parser = argparse.ArgumentParser(description="W.O.L.F. Fibonacci Federation Gate (F1-F13)")
    parser.add_argument("--mode", choices=["all", "staged", "push", "ci"], default="all")
    parser.add_argument("--strict-assets", action="store_true", help="Fail even when missing family portraits have fallback_initials")
    parser.add_argument("--strict-hygiene", action="store_true", help="Fail on stray backup clutter in working tree")
    parser.add_argument("--live-url", default="", help="Run F21 Live Production Truth Gate against base URL")
    args = parser.parse_args()

    t0 = time.perf_counter()
    branch = get_branch()
    staged = get_staged_files()
    node_bin = shutil.which("node")

    print(f">> F1 [1]: Branch Isolation, Discovery & Syntax Gate (mode={args.mode})")
    if args.mode == "ci":
        log_pass("F1", f"CI mode active (ref='{branch}', head={get_head_short()}).")
    elif branch in ("main", "master"):
        if args.mode == "push":
            dirty = bool(run_cmd(["git", "status", "--porcelain"]).stdout.strip())
            promoted = (os.environ.get("WOLF_PROMOTE_MAIN") == "1" or run_cmd(["git", "merge-base", "--is-ancestor", "HEAD", "testing-ground"]).returncode == 0 or run_cmd(["git", "merge-base", "--is-ancestor", "testing-ground", "HEAD"]).returncode == 0)
            if not dirty and promoted:
                log_pass("F1", f"Promotion push on '{branch}' verified (clean tree & promoted from testing-ground).")
            else:
                log_fail("F1", f"Push blocked on '{branch}': working tree must be clean and promoted from 'testing-ground'.")
        else:
            log_fail("F1", f"Direct commit/check blocked on protected branch '{branch}'. Use 'testing-ground'.")
    elif branch == "HEAD":
        log_warn("F1", "Detached HEAD detected outside --mode ci; verify you are not modifying main.")
    else:
        log_pass("F1", f"Branch '{branch}' verified (non-main).")

    if args.mode == "staged":
        base_set = staged + [p for p in CORE_ANCHORS if os.path.isfile(os.path.join(REPO_DIR, p))]
    else:
        base_set = get_all_tracked_auditable() + staged + [p for p in CORE_ANCHORS if os.path.isfile(os.path.join(REPO_DIR, p))]

    audit_targets = sorted(set(p for p in base_set if os.path.isfile(os.path.join(REPO_DIR, p))))
    hash_targets = sorted(set(audit_targets + ([GATE_REL] if os.path.isfile(os.path.join(REPO_DIR, GATE_REL)) else [])))
    initial_hashes = {p: sha256_file(p) for p in hash_targets}
    log_pass("F1", f"Locked initial SHA-256 across {len(initial_hashes)} file(s) ({len(audit_targets)} audited)")

    tmp_dir = os.environ.get("TMPDIR", tempfile.gettempdir())
    json_ok = js_ok = html_ok = py_ok = 0

    for rel in audit_targets:
        full = os.path.join(REPO_DIR, rel)
        if rel.endswith(".json"):
            try:
                raw = open(full, encoding="utf-8").read()
                json.loads(raw)
                if len(raw) > 48000 and "telemetry" not in rel:
                    log_fail("F1", f"{rel} is {len(raw)} chars (exceeds 48KB Sheet cell safety cap)")
                else:
                    json_ok += 1
            except Exception as exc:
                log_fail("F1", f"Invalid JSON in {rel}: {exc}")
        elif rel.endswith((".js", ".mjs")):
            if not node_bin:
                log_fail("F1", f"Node.js missing; cannot syntax-check {rel}")
                continue
            chk = run_cmd([node_bin, "--check", full])
            if chk.returncode == 0:
                js_ok += 1
            else:
                log_fail("F1", f"JS syntax error in {rel}: {chk.stderr.strip()[:240]}")
        elif rel.endswith(".py"):
            tmp_pyc = os.path.join(tmp_dir, f"wolf_py_{os.getpid()}.pyc")
            try:
                py_compile.compile(full, cfile=tmp_pyc, doraise=True)
                py_ok += 1
            except py_compile.PyCompileError as exc:
                log_fail("F1", f"Python syntax error in {rel}: {exc.msg}")
            finally:
                if os.path.exists(tmp_pyc):
                    os.remove(tmp_pyc)
        elif rel.endswith(".html"):
            html = open(full, encoding="utf-8").read()
            if "</html>" not in html.lower():
                log_fail("F1", f"Truncated HTML (missing </html>): {rel}")
            script_idx = 0
            for attrs, body in SCRIPT_BLOCK_RE.findall(html):
                if re.search(r"\bsrc\s*=", attrs, re.I):
                    continue
                type_m = re.search(r'\btype\s*=\s*["\']?([^"\'\s>]+)', attrs, re.I)
                stype = type_m.group(1).lower() if type_m else ""
                if stype in ("application/ld+json", "importmap"):
                    try:
                        json.loads(body)
                    except Exception as exc:
                        log_fail("F1", f"Invalid inline {stype} in {rel}: {exc}")
                    continue
                if stype and stype not in ("text/javascript", "application/javascript", "module"):
                    continue
                if not node_bin:
                    log_fail("F1", f"Node.js missing; cannot syntax-check inline JS in {rel}")
                    break
                ext = ".mjs" if stype == "module" else ".js"
                script_idx += 1
                tmp_js = os.path.join(tmp_dir, f"wolf_gate_{os.getpid()}_{script_idx}{ext}")
                try:
                    with open(tmp_js, "w", encoding="utf-8") as tf:
                        tf.write(body)
                    chk = run_cmd([node_bin, "--check", tmp_js])
                    if chk.returncode != 0:
                        log_fail("F1", f"Inline JS syntax error in {rel} (block #{script_idx}): {chk.stderr.strip()[:240]}")
                finally:
                    if os.path.exists(tmp_js):
                        os.remove(tmp_js)
            html_ok += 1

    log_pass("F1", f"Syntax pass summary: {html_ok} HTML, {js_ok} JS/MJS, {json_ok} JSON, {py_ok} PY")

    print(">> F2 [2]: Cross-File Asset, Route & Manifest-Sync Resolution")
    redirect_routes = load_redirect_routes()
    refs_checked = 0
    portrait_warns = 0

    for rel in audit_targets:
        full = os.path.join(REPO_DIR, rel)
        if not rel.endswith((".html", ".json")):
            continue
        content = open(full, encoding="utf-8", errors="ignore").read()
        base_dir = os.path.dirname(full)

        if rel == "family_manifest.json":
            try:
                manifest = json.loads(content)
                for member in manifest.get("members", []):
                    ref = member.get("media", "")
                    if not ref or ref.startswith(("http://", "https://", "data:")):
                        continue
                    target = os.path.normpath(os.path.join(REPO_DIR, ref.lstrip("/")))
                    refs_checked += 1
                    if not os.path.exists(target):
                        has_fallback = bool(str(member.get("fallback_initials", "")).strip())
                        if has_fallback and not args.strict_assets:
                            portrait_warns += 1
                        else:
                            log_fail("F2", f"Missing portrait in {rel} -> '{ref}'")
                if portrait_warns:
                    log_warn("F2", f"{portrait_warns} family portrait(s) pending on disk (covered by fallback_initials; use --strict-assets to hard-fail)")
            except Exception:
                pass
            continue

        refs = re.findall(r'(?:src|href)=["\']([^"\'#?]+)["\']', content) if rel.endswith(".html") else re.findall(r'"media"\s*:\s*"([^"]+)"', content)
        for ref in refs:
            if not ref or "${" in ref or "{" in ref:
                continue
            if ref.startswith(("http://", "https://", "data:", "mailto:", "tel:", "sms:", "javascript:")):
                continue
            norm_route = "/" + ref.lstrip("/").rstrip("/") if ref.startswith("/") else ""
            if norm_route and norm_route in redirect_routes:
                refs_checked += 1
                continue
            target = os.path.join(REPO_DIR, ref.lstrip("/")) if ref.startswith("/") else os.path.normpath(os.path.join(base_dir, ref))
            candidates = [target]
            if not os.path.splitext(target)[1]:
                candidates.extend([
                    target + ".html",
                    os.path.join(target, "index.html"),
                    os.path.join(REPO_DIR, "apps", os.path.basename(target), "index.html"),
                ])
            refs_checked += 1
            if not any(os.path.exists(c) for c in candidates):
                log_fail("F2", f"Missing asset/route in {rel} -> '{ref}'")

    # Manifest-to-memorial inline sync check
    mf_path = os.path.join(REPO_DIR, "family_manifest.json")
    mem_path = os.path.join(REPO_DIR, "memorial.html")
    if os.path.isfile(mf_path) and os.path.isfile(mem_path):
        try:
            mf_ids = [m.get("id") for m in json.loads(open(mf_path, encoding="utf-8").read()).get("members", [])]
            mem_txt = open(mem_path, encoding="utf-8").read()
            m_inline = re.search(r"const\s+FAMILY_DATA\s*=\s*(\{.*?\});", mem_txt, re.S)
            if m_inline:
                inline_ids = [m.get("id") for m in json.loads(m_inline.group(1)).get("members", [])]
                if mf_ids != inline_ids:
                    log_fail("F2", f"Manifest drift: family_manifest.json ({len(mf_ids)} IDs) != memorial.html FAMILY_DATA ({len(inline_ids)} IDs)")
                else:
                    log_pass("F2", f"Manifest sync verified: family_manifest.json == memorial.html ({len(mf_ids)} members)")
        except Exception as exc:
            log_warn("F2", f"Could not parse inline FAMILY_DATA sync check: {exc}")

    # Human-in-the-loop & 911 emergency reachability check
    hl_path = os.path.join(REPO_DIR, "assets", "wolf_human_loop.js")
    if not os.path.isfile(hl_path):
        log_fail("F2", "Missing universal human-contact module: assets/wolf_human_loop.js")
    else:
        hl_txt = open(hl_path, encoding="utf-8").read().lower()
        if "if this is an emergency, call 911" not in hl_txt or "tel:911" not in hl_txt:
            log_fail("F2", "assets/wolf_human_loop.js missing required 'If this is an emergency, call 911' / tel:911 safeguard")
        elif "google meet" not in hl_txt:
            log_fail("F2", "assets/wolf_human_loop.js missing face-to-face Google Meet hook")
        else:
            log_pass("F2", "Verified 911 emergency safeguard, direct human line & Google Meet dock (assets/wolf_human_loop.js)")
    hl_missing = []
    for rel in audit_targets:
        if not rel.endswith(".html"):
            continue
        html_txt = open(os.path.join(REPO_DIR, rel), encoding="utf-8").read()
        if re.search(r'http-equiv\s*=\s*["\']refresh["\']', html_txt, re.I):
            continue
        if "/assets/wolf_human_loop.js" not in html_txt:
            hl_missing.append(rel)
    if hl_missing:
        log_fail("F2", f"Pages missing human-contact/911 dock: {', '.join(hl_missing)}")
    else:
        log_pass("F2", "100% of non-redirect HTML pages carry the direct human, Google Meet & 911 dock")

    log_pass("F2", f"Verified {refs_checked} local asset/link reference(s)")

    print(">> F3 [3]: Security, PQC Posture, Identity, Throttle & Logic Audit")
    for rel in audit_targets:
        full = os.path.join(REPO_DIR, rel)
        if rel in SELF_SKIP_FILES or rel.startswith(INTERNAL_SKIP_PREFIXES):
            continue
        with open(full, "rb") as _bf:
            if b"\x00" in _bf.read(1024):
                continue
        content = open(full, encoding="utf-8", errors="ignore").read()

        # Private key / secret material scan across ALL audited files
        pk = PRIVATE_KEY_RE.search(content)
        if pk:
            ln = line_number_at(content, pk.start())
            log_fail("F3", f"Private key material detected in {rel}:{ln}")

        # Public-file leak & placeholder scan (non-.py)
        if rel.endswith((".html", ".json", ".js", ".mjs")):
            seen_leaks = set()
            for m in FORBIDDEN_LEAK_RE.finditer(content):
                tok = m.group(0).lower()
                if tok not in seen_leaks:
                    seen_leaks.add(tok)
                    ln = line_number_at(content, m.start())
                    log_fail("F3", f"Leak/placeholder '{m.group(0)}' in {rel}:{ln}")

            for m in POLLING_TIMER_RE.finditer(content):
                ms = int(m.group(1))
                if 1500 <= ms < 300000:
                    ln = line_number_at(content, m.start())
                    log_fail("F3", f"Sub-300s background interval ({ms}ms) in {rel}:{ln}")

        # Identity/name guardrail (now includes build_family_hall.py!)
        if os.path.basename(rel) in NAME_GUARD_FILES:
            seen_names = set()
            for m in FORBIDDEN_NAME_RE.finditer(content):
                tok = m.group(0).lower()
                if tok not in seen_names:
                    seen_names.add(tok)
                    ln = line_number_at(content, m.start())
                    log_fail("F3", f"Forbidden/misspelled name '{m.group(0)}' in {rel}:{ln}")

    # Local PQC & secret file permission posture check (skipped in remote CI)
    if args.mode != "ci":
        ssh_cfg = os.path.expanduser("~/.ssh/config")
        if os.path.isfile(ssh_cfg):
            cfg_txt = open(ssh_cfg, encoding="utf-8", errors="ignore").read()
            if "mlkem768x25519-sha256" in cfg_txt:
                log_pass("F3", "PQC SSH transport verified (mlkem768x25519-sha256 active in ~/.ssh/config)")
            else:
                log_warn("F3", "PQC KexAlgorithms (mlkem768x25519-sha256) not found in ~/.ssh/config")
        for sec_file in ("~/.wolf_secrets", "~/.wolf_secrets.env", "~/.config/wolf_citadel/wolf_secrets.age"):
            p = os.path.expanduser(sec_file)
            if os.path.isfile(p):
                mode = stat.S_IMODE(os.stat(p).st_mode)
                if mode & 0o077:
                    log_fail("F3", f"Overly broad permissions ({oct(mode)}) on {sec_file}; run chmod 600")
                else:
                    log_pass("F3", f"Secret file permissions locked ({oct(mode)}): {sec_file}")

    triad_script = os.path.join(REPO_DIR, "scripts", "wolf_triad_fib_check.py")
    if os.path.exists(triad_script):
        t = run_cmd([sys.executable, triad_script])
        if t.returncode == 0:
            log_pass("F21/F34/F55", "Global recursive triad, node mesh & telemetry parity passed")
        else:
            log_fail("F21/F34/F55", f"wolf_triad_fib_check.py failed: {t.stderr.strip() or t.stdout.strip()}")

    if not any(f.startswith("[F3]") for f in failures):
        log_pass("F3", "Zero leaks, private keys, placeholders, name typos, or sub-300s polls")

    print(">> F5 [5]: Spiral Back-Check (Fingerprint & Gate Self-Integrity)")
    drifted = [p for p, h in initial_hashes.items() if sha256_file(p) != h]
    live_telemetry = [p for p in drifted if p.endswith("telemetry.json")]
    code_drifted = [p for p in drifted if p not in live_telemetry]
    if code_drifted:
        log_fail("F5", f"Fingerprint mutated mid-gate: {', '.join(code_drifted)}")
    else:
        if live_telemetry:
            log_pass("F5", f"Live daemon tick observed on {', '.join(live_telemetry)} (static code lock intact)")
        log_pass("F5", f"All {len(initial_hashes) - len(live_telemetry)} static file(s) (including gate script) held exact SHA-256 stability")

    print(">> F8 [8]: Repo Hygiene & Backup Clutter Gate")
    status_lines = run_cmd(["git", "status", "--porcelain"]).stdout.splitlines()
    clutter = []
    for ln in status_lines:
        path = ln[3:].strip().split(" -> ")[-1]
        if BACKUP_CLUTTER_RE.search(path) and os.path.exists(os.path.join(REPO_DIR, path)):
            clutter.append(path)
    tracked_clutter = [
        p.strip()
        for p in run_cmd(["git", "ls-files"]).stdout.splitlines()
        if BACKUP_CLUTTER_RE.search(p.strip()) and os.path.exists(os.path.join(REPO_DIR, p.strip()))
    ]
    all_clutter = sorted(set(clutter + tracked_clutter))
    if all_clutter:
        msg = f"Stray backup/dump artifact(s) in repo: {', '.join(all_clutter)}"
        if args.strict_hygiene or args.mode == "ci":
            log_fail("F8", msg)
        else:
            log_warn("F8", msg)
    else:
        log_pass("F8", "Zero stray backup/dump artifacts in working tree or index")

    # F14: Permanent UX, Focus Guard, Ergonomics & Zero Admin Leak Gate
    f14_issues = []
    from pathlib import Path
    fb_js = Path("assets/wolf-feedback.js")
    if fb_js.exists():
        fb_txt = fb_js.read_text(encoding="utf-8", errors="ignore")
        if 'addEventListener("resize", renderTexts' in fb_txt:
            f14_issues.append("assets/wolf-feedback.js binds unguarded resize->renderTexts (Chrome focus lockout)")
    css = Path("wolf-responsive.css")
    if css.exists():
        css_txt = css.read_text(encoding="utf-8", errors="ignore")
        if "16px" not in css_txt or "scroll-margin-top" not in css_txt:
            f14_issues.append("wolf-responsive.css missing 16px input lock or scroll-margin-top")
    secret_hits = []
    for p in Path(".").rglob("*"):
        if ".git" in p.parts or p.suffix not in (".html", ".js"):
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
        for tok in ("WEBHOOK_AUTH_TOKEN", "ADMIN_TOKEN", "dispatch_key", "driver_token"):
            if tok in t:
                secret_hits.append(f"{p}:{tok}")
    if secret_hits:
        f14_issues.append("Public secret/token leak: " + ", ".join(secret_hits[:5]))
    if f14_issues:
        for msg in f14_issues:
            log_fail("F14", msg)
    else:
        log_pass("F14", "UX focus guard, 16px mobile ergonomics & zero public admin/token leaks verified")

    # F21 Live Production Truth Gate hook
    if getattr(args, "live_url", ""):
        import wolf_f21_live_gate
        rc_f21 = wolf_f21_live_gate.run_live_audit(args.live_url)
        if rc_f21 == 0:
            log_pass("F21", f"Live edge verified GREEN at {args.live_url}")
        else:
            log_fail("F21", f"Live edge FAILED truth gate at {args.live_url}")

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    status = "RED" if failures else "GREEN"

    print(">> F13 [13]: Permanence Receipt Chain")
    if args.mode != "ci":
        gate_sha = initial_hashes.get(GATE_REL, "unknown")
        rhash = write_permanence_receipt(branch, args.mode, gate_sha, elapsed_ms, status)
        log_pass("F13", f"Receipt chained to ~/.wolf_gate_ledger.jsonl ({rhash[:16]}...)")
    else:
        log_pass("F13", "CI run verified (local ledger skipped)")

    print("=" * 50)
    if failures:
        print(f"FEDERATION GATE: RED ({len(failures)} FAIL, {len(warnings)} WARN) in {elapsed_ms:.1f}ms - BLOCKED")
        print("=" * 50)
        sys.exit(1)

    print(f"FEDERATION GATE: GREEN (0 FAIL, {len(warnings)} WARN) in {elapsed_ms:.1f}ms - CLEAR")
    print("=" * 50)
    sys.exit(0)


if __name__ == "__main__":
    main()
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
