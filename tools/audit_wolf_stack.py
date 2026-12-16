#!/usr/bin/env python3
"""
W.O.L.F. End-to-End Architecture Audit (Books -> Lore Bridge -> Citadel Games)
Signature: 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def check_json(rel_path: str):
    p = ROOT / rel_path
    if not p.exists():
        return False, f"MISSING: {rel_path}"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return True, data
    except Exception as exc:
        return False, f"INVALID JSON ({rel_path}): {exc}"

def main():
    print("=== W.O.L.F. FULL-STACK ARCHITECTURE AUDIT ===")

    ok_m, m_data = check_json("books/dreams_of_chaos/chapters_manifest.json")
    if ok_m:
        chs = [c["chapter"] for c in m_data.get("chapters", [])]
        print(f"[PASS] Book Manifest: {len(chs)} chapters compiled -> {chs}")
    else:
        print(f"[FAIL] {m_data}")

    ok_r, r_data = check_json("books/dreams_of_chaos/roster_manifest.json")
    if ok_r:
        chars = r_data.get("characters", [])
        with_stats = sum(1 for c in chars if "game_stats" in c)
        print(f"[PASS] Roster & Game Stat Bridge: {len(chars)} characters ({with_stats}/{len(chars)} mapped to Citadel dice/rift stats)")
    else:
        print(f"[FAIL] {r_data}")

    ok_c, c_data = check_json("books/dreams_of_chaos/community_chronicles.json")
    if ok_c:
        print(f"[PASS] Community Side-Story Ledger: {len(c_data.get('entries', []))} seed entries | open_hall={c_data.get('open_hall_enabled')}")
    else:
        print(f"[FAIL] {c_data}")

    for html_rel in [
        "apps/dreams_of_chaos/index.html",
        "apps/dreams_of_chaos/awakening_forge.html",
        "apps/citadel/index.html",
        
        "memorial.html",
        "index.html"
    ]:
        p = ROOT / html_rel
        status = "[PASS]" if p.exists() else "[WARN]"
        print(f"{status} Surface: {html_rel} ({'present' if p.exists() else 'not found'})")

    print("=== AUDIT COMPLETE ===")

if __name__ == "__main__":
    main()
