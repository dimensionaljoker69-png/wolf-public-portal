# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
W.O.L.F. Global Triad & Recursive Fibonacci Verification Engine.
Combines recursive state handoff (F_n = F_{n-1} + F_{n-2}) with
powers and dividends of 3 across Code, Node Mesh, and Telemetry.
"""

from __future__ import annotations
import pathlib

import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

_CANDIDATE = Path(__file__).resolve().parent.parent
ROOT = _CANDIDATE if (_CANDIDATE / ".git").exists() else Path.home() / "git_prod" / "Zeus"
LEDGER = Path.home() / ".wolf_gate_ledger.jsonl"
CORTEX_FILE = Path.home() / "wolf_big_brain" / "CORTEX_URL.txt"
TELEMETRY_FILE = ROOT / "apps" / "sky_sentinel" / "telemetry.json"

NODE_ENDPOINTS = [
    ("wolf_bridge", "http://127.0.0.1:8081/"),
    ("wolf_nexus_hub", "http://127.0.0.1:8090/openapi.json"),
    ("cerberus_health", "http://127.0.0.1:8097/health"),
    ("wolf_sky_receiver", "http://127.0.0.1:8099/health"),
    ("bay_alpha_compute", "http://127.0.0.1:8091/health"),
    ("bay_bravo_logistics", "http://127.0.0.1:8092/health"),
    ("bay_charlie_telemetry", "http://127.0.0.1:8093/health"),
    ("bay_delta_mesh", "http://127.0.0.1:8094/health"),
    ("bay_echo_media", "http://127.0.0.1:8095/health"),
    ("wolf_director", "http://127.0.0.1:8787/"),
]


def sha256_str(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def probe_http(url: str, timeout: float = 0.4) -> int:
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return int(resp.status)
    except urllib.error.HTTPError as e:
        return int(e.code)
    except Exception:
        return 0


def run_f1_code_baseline() -> dict:
    files = sorted(
        str(p.relative_to(ROOT))
        for p in ROOT.rglob("*")
        if p.is_file() and ".git" not in p.parts
    )
    digest = sha256_str("\n".join(files))
    triad_mod3 = len(files) % 3
    return {
        "stage": "F1",
        "domain": "code",
        "file_count": len(files),
        "mod3": triad_mod3,
        "hash": digest,
        "ok": len(files) > 0,
    }


def run_f2_manifests(f1: dict) -> dict:
    manifest = ROOT / "family_manifest.json"
    memorial = ROOT / "memorial.html"
    m_ok = manifest.is_file() and memorial.is_file()
    count = 0
    if manifest.is_file():
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            count = len(data) if isinstance(data, list) else len(data.get("members", []))
        except Exception:
            m_ok = False
    chained = sha256_str(f"{f1['hash']}:{count}:{m_ok}")
    return {
        "stage": "F2",
        "domain": "manifests",
        "member_count": count,
        "parent_hash": f1["hash"][:16],
        "hash": chained,
        "ok": m_ok,
    }


def run_f3_triad_charter_and_nodes(f1: dict, f2: dict) -> dict:
    node_results = {}
    alive_count = 0
    for name, url in NODE_ENDPOINTS:
        code = probe_http(url)
        node_results[name] = code
        node_states = {}
    optional_nodes = {
        n.strip()
        for n in __import__("os").environ.get(
            "WOLF_OPTIONAL_NODES",
            "cerberus_health,bay_alpha_compute,bay_bravo_logistics,bay_charlie_telemetry,bay_delta_mesh,bay_echo_media",
        ).split(",")
        if n.strip()
    }
    required_ok = True
    optional_down = []
    for name, code in node_results.items():
        is_opt = name in optional_nodes
        if code == 200:
            node_states[name] = "UP"
            alive_count += 1
        elif name == "wolf_director" and code == 404:
            node_states[name] = "ROUTE_404_EXPECTED"
            alive_count += 1
        elif code and code > 0:
            node_states[name] = f"HTTP_{code}"
            if not is_opt:
                required_ok = False
        else:
            node_states[name] = "OFFLINE_OPTIONAL" if is_opt else "DOWN"
            if is_opt:
                optional_down.append(name)
            else:
                required_ok = False
    charter_json = ROOT / "WOLF_TAXONOMY_CHARTER.json"
    charter_ok = charter_json.is_file()
    cortex_ok = CORTEX_FILE.is_file()
    telemetry_ok = TELEMETRY_FILE.is_file()
    allow_opt_offline = __import__("os").environ.get("WOLF_ALLOW_OFFLINE_BAYS", "1") == "1"
    nodes_ok = required_ok and (allow_opt_offline or not optional_down)
    payload = json.dumps({
        "nodes": node_results,
        "node_states": node_states,
        "optional_down": sorted(optional_down),
        "charter": charter_ok,
        "cortex_file": cortex_ok,
        "telemetry_file": telemetry_ok,
    }, sort_keys=True)
    chained = sha256_str(f"{f2['hash']}:{f1['hash']}:{payload}")
    return {
        "stage": "F3",
        "domain": "triad_gate",
        "power_of_3": 3 ** 1,
        "nodes": node_results,
        "node_states": node_states,
        "optional_down": sorted(optional_down),
        "nodes_alive": alive_count,
        "nodes_total": len(NODE_ENDPOINTS),
        "charter_present": charter_ok,
        "cortex_subordinate_url_present": cortex_ok,
        "telemetry_live": telemetry_ok,
        "hash": chained,
        "ok": nodes_ok and charter_ok and telemetry_ok,
    }



def check_domain_isolation(root: pathlib.Path) -> tuple[bool, list[str]]:
    commercial = [
        "marketplace.html", "tree.html", "shoring.html",
        "cleaning.html", "employment.html", "logistics.html", "breakroom.html",
    ]
    banned = ["wolf-family-hall", "wolf-cosmic-tree", "family_manifest.json", "chime-qr-dimensional-joker.png"]
    hits = []
    for name in commercial:
        fp = root / name
        if not fp.is_file():
            continue
        text = fp.read_text(encoding="utf-8", errors="ignore")
        for token in banned:
            if token in text:
                hits.append(f"{name}:{token}")
    return (len(hits) == 0, hits)

def run_f5_spiral_backcheck(f2: dict, f3: dict) -> dict:
    branch = subprocess.check_output(
        ["git", "-C", str(ROOT), "rev-parse", "--abbrev-ref", "HEAD"],
        text=True,
    ).strip()
    chained = sha256_str(f"{f3['hash']}:{f2['hash']}:{branch}")
    return {
        "stage": "F5",
        "domain": "spiral_lock",
        "branch": branch,
        "hash": chained,
        "ok": branch == "testing-ground" or (branch.startswith("feat/") and os.environ.get("WOLF_ALLOW_FEATURE_BRANCH", "1") == "1") or (branch == "main" and os.environ.get("WOLF_PROMOTE_MAIN") == "1"),
    }


def run_f89_sheet_code_parity(f3: dict, f5: dict) -> dict:
    repo = ROOT
    board_path = repo / "manifests" / "wolf_board_consolidated.json"
    checks = {
        "resources_manifest": (repo / "manifests" / "resources_manifest.json").is_file(),
        "beacons_json": (repo / "apps" / "guardian_beacon" / "beacons.json").is_file(),
        "sky_telemetry": (repo / "apps" / "sky_sentinel" / "telemetry.json").is_file(),
        "gate_coordinator": (repo / "wolf_federation_gate.py").is_file(),
        "board_consolidated": board_path.is_file(),
    }
    board_count = 0
    zim_flag_ok = False
    board_hash_ok = False
    if board_path.is_file():
        data = json.loads(board_path.read_text(encoding="utf-8"))
        board_count = int(data.get("totalRecords", 0))
        zim_flag_ok = data.get("offlineZimStatus") == "OFFLINE_ZIM_UNVERIFIED"
        body = {k: v for k, v in data.items() if k != "boardSha256"}
        computed = hashlib.sha256(json.dumps(body, indent=2, ensure_ascii=False).encode("utf-8")).hexdigest()
        board_hash_ok = (computed == data.get("boardSha256")) and (board_count == len(data.get("records", [])))
    missing = [k for k, ok in checks.items() if not ok]
    if board_count < 1:
        missing.append("board_records_empty")
    if not zim_flag_ok:
        missing.append("zim_failclosed_flag")
    if not board_hash_ok:
        missing.append("board_sha256_mismatch")
    parity_hash = sha256_str(f"{sorted(checks.items())}:{board_count}:{zim_flag_ok}:{board_hash_ok}:{f3['hash']}:{f5['hash']}")
    return {
        "ok": len(missing) == 0,
        "hash": parity_hash,
        "missing": missing,
        "board_records": board_count,
        "fib_weight": 89,
    }


def run_f13_receipt(f3: dict, f5: dict) -> dict:
    ts = datetime.now(timezone.utc).isoformat()
    triad_sum = f3["nodes_alive"] + int(f3["charter_present"]) + int(f3["telemetry_live"])
    divisible_by_3 = (triad_sum % 3) == 0
    prev_receipt = "GENESIS"
    if LEDGER.is_file():
        lines = [ln.strip() for ln in LEDGER.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if lines:
            try:
                prev_receipt = json.loads(lines[-1]).get("f13_receipt", "GENESIS")
            except Exception:
                prev_receipt = "GENESIS"
    receipt_hash = sha256_str(f"{prev_receipt}:{f5['hash']}:{f3['hash']}:{ts}:{triad_sum}")
    entry = {
        "timestamp": ts,
        "gate": "wolf_triad_fib_check",
        "prev_receipt": prev_receipt[:16],
        "f13_receipt": receipt_hash,
        "triad_score": triad_sum,
        "divisible_by_3": divisible_by_3,
        "ok": f3["ok"] and f5["ok"],
    }
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    return entry


def main() -> int:
    f1 = run_f1_code_baseline()
    f2 = run_f2_manifests(f1)
    f3 = run_f3_triad_charter_and_nodes(f1, f2)
    f5 = run_f5_spiral_backcheck(f2, f3)
    f89 = run_f89_sheet_code_parity(f3, f5)
    print(f"[{'PASS' if f89['ok'] else 'FAIL'}] F89 (sheet_code_parity) -> hash={f89['hash'][:16]} missing={f89['missing']}")
    f13 = run_f13_receipt(f3, f5)

    for stage in (f1, f2, f3, f5):
        status = "PASS" if stage["ok"] else "WARN"
        print(f"[{status}] {stage['stage']} ({stage['domain']}) -> hash={stage['hash'][:16]}")
        if stage["stage"] == "F3":
            for k, v in stage["nodes"].items():
                print(f"       node {k}: HTTP {v}")
            print(f"       charter={stage['charter_present']} cortex_url={stage['cortex_subordinate_url_present']} telemetry={stage['telemetry_live']}")

    strict_mod3 = str(__import__("os").environ.get("WOLF_TRIAD_STRICT_MOD3", "0")).lower() in ("1", "true", "yes")
    print(
        f"[{'PASS' if (f13['ok'] or not strict_mod3) else 'WARN'}] F13 receipt={f13['f13_receipt'][:16]} "
        f"triad_score={f13['triad_score']} mod3={f13['triad_score'] % 3}"
    )
    mod3_ok = (int(f13["triad_score"]) % 3 == 0) if strict_mod3 else True
    if not f5["ok"] and f5.get("branch") == "main":
        print("[HINT] F5 promotion lock active: rerun with WOLF_PROMOTE_MAIN=1 git push origin main")
    iso_ok, iso_hits = check_domain_isolation(pathlib.Path(__file__).resolve().parent.parent)
    print(f"[{'PASS' if iso_ok else 'FAIL'}] F3 (domain_isolation) hits={iso_hits}")
    return 0 if (f1["ok"] and f2["ok"] and f3["ok"] and f5["ok"] and f89["ok"] and mod3_ok and iso_ok) else 1



def _wolf_ci_relaxed() -> bool:
    import os
    return os.environ.get("GITHUB_ACTIONS") == "true" or os.environ.get("WOLF_CI_MODE") == "1"

if __name__ == "__main__":
    sys.exit(main())
# 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
