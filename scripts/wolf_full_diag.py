import json, os, re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(os.environ.get("TMPDIR", "/tmp")) / "wolf_diag"
OUT_DIR.mkdir(parents=True, exist_ok=True)

def run_cmd(cmd, timeout=120):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        out = (p.stdout or "") + ("\n" + p.stderr if p.stderr else "")
        return p.returncode, out.strip(), round((time.time() - t0) * 1000, 1)
    except Exception as e:
        return 1, f"EXCEPTION: {e}", round((time.time() - t0) * 1000, 1)

branch_rc, branch_out, _ = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"])
status_rc, status_out, _ = run_cmd(["git", "status", "-sb"])
hooks_rc, hooks_out, _ = run_cmd(["bash", "-lc", "ls -la .git/hooks 2>/dev/null; grep -rnE 'WOLF_TRIAD_STRICT_MOD3|wolf_triad_fib_check|wolf_federation_gate' .git/hooks ./scripts 2>/dev/null || true"])

triad_path = ROOT / "scripts" / "wolf_triad_fib_check.py"
if triad_path.exists():
    triad_rc, triad_out, triad_ms = run_cmd(["python3", str(triad_path)])
else:
    triad_rc, triad_out, triad_ms = 127, f"MISSING: {triad_path}", 0.0

gate_cmd = ["python3", "./wolf_federation_gate.py"]
if branch_out.strip() == "main":
    gate_cmd += ["--mode", "staged"]
gate_rc, gate_out, gate_ms = run_cmd(gate_cmd, timeout=180)

combined = "\n".join([
    f"BRANCH={branch_out.strip()} (rc={branch_rc})",
    f"TRIAD_RC={triad_rc} ({triad_ms}ms)",
    f"GATE_RC={gate_rc} ({gate_ms}ms)",
    "--- GIT STATUS ---", status_out,
    "--- HOOKS/ENV REFS ---", hooks_out,
    "--- TRIAD OUTPUT ---", triad_out,
    "--- GATE OUTPUT ---", gate_out,
])

failures, warnings, probes = [], [], []
for line in combined.splitlines():
    s = line.strip()
    if re.search(r"(\[FAIL\]|^FAIL:|error:|EXCEPTION:|MISSING:)", s, re.I):
        failures.append(s)
    if re.search(r"(\[WARN\]|WARN=|\bWARN\b)", s, re.I):
        warnings.append(s)
    if re.search(r"\bHTTP\s+(?!200\b)\d{3}\b|\bnode\s+\S+:\s*HTTP\s+\d{3}\b", s):
        probes.append(s)


# DEDUPE_PATCH_V1
def _dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

report = {
    "branch": branch_out.strip(),
    "triad_rc": triad_rc,
    "gate_rc": gate_rc,
    "counts": {"failures": len(failures), "warnings": len(warnings), "probes": len(probes)},
    "failures": _dedupe_keep_order(failures),
    "warnings": _dedupe_keep_order([w for w in warnings if "FEDERATION GATE:" not in w and "Files Locked :" not in w]),
    "probes": _dedupe_keep_order(probes),
}

(OUT_DIR / "latest_diag.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
(OUT_DIR / "latest_diag.log").write_text(combined + "\n", encoding="utf-8")

print("=== W.O.L.F. FULL DIAGNOSTIC REPORT ===")
print(f"Branch: {report['branch']} | Triad RC: {triad_rc} | Gate RC: {gate_rc}")
print(f"Totals: FAIL={len(failures)} | WARN={len(warnings)} | PROBES={len(probes)}")
print("\n[ALL FAILURES]")
for x in failures or ["<none>"]: print("  -", x)
print("\n[ALL WARNINGS]")
for x in warnings or ["<none>"]: print("  -", x)
print("\n[HTTP / NODE PROBES]")
for x in probes or ["<none>"]: print("  -", x)
print(f"\nSaved: {OUT_DIR / 'latest_diag.log'}")
print(f"Saved: {OUT_DIR / 'latest_diag.json'}")
sys.exit(1 if (failures or triad_rc != 0 or gate_rc != 0) else 0)
