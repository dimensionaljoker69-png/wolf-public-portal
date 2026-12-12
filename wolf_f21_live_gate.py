#!/usr/bin/env python3
"""W.O.L.F. F21 [21]: Live Production Truth Gate (Three-Pillar Edition, Forge Retired).

Defeats silent SPA fallbacks and stale edge deployments by verifying:
  F21.1 - Anti-Soft-200 JS MIME & 911/Google Meet payload integrity
  F21.2 - Three-Pillar + Memorial route distinctness (/, /memorial.html, /marketplace.html, /apps/dj/)
  F21.3 - True 404 canary (detects silent 200 HTML masking)
  F21.4 - Live build_manifest.json deterministic tree_fingerprint parity
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
STAMP_FILES = [
    "index.html",
    "help.html",
    "memorial.html",
    "marketplace.html",
    "apps/dj/index.html",
    "assets/wolf_human_loop.js",
]
UA = "WOLF-F21-TruthGate/3.1"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_local_fingerprint():
    files = {}
    for rel in STAMP_FILES:
        fp = os.path.join(REPO_DIR, rel)
        if os.path.isfile(fp):
            files[rel] = sha256_file(fp)
    canonical = json.dumps(files, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()[:16], files


def git_short_sha(ref="HEAD"):
    try:
        return subprocess.check_output(
            ["git", "-C", REPO_DIR, "rev-parse", "--short", ref],
            text=True, stderr=subprocess.DEVNULL
        ).strip()
    except Exception:
        return "unknown"


def write_manifest():
    fingerprint, files = compute_local_fingerprint()
    manifest = {
        "schema": "wolf-f21-three-pillar-v3",
        "architecture": "3-pillar",
        "pillars": {
            "pillar_1_resources": ["/", "/help", "/memorial.html"],
            "pillar_2_marketplace": ["/marketplace.html"],
            "pillar_3_dark_jester_gaming": [
                "/apps/dj/",
                "/apps/citadel/",
                "/apps/spin/",
                "/apps/vector-arena/",
            ],
        },
        "tree_fingerprint": fingerprint,
        "base_sha": git_short_sha("HEAD"),
        "built_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": files,
    }
    out_path = os.path.join(REPO_DIR, "build_manifest.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"[PASS] [F21] Stamped build_manifest.json (3-pillar, tree_fingerprint={fingerprint}, files={len(files)})")
    return manifest


def fetch(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            return resp.status, (resp.headers.get("Content-Type") or "").lower(), resp.geturl(), body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore") if e.fp else ""
        return e.code, (e.headers.get("Content-Type") or "").lower(), url, body
    except Exception as e:
        return 0, "", url, str(e)


def extract_title(html):
    m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def run_live_audit(base_url):
    base = base_url.rstrip("/")
    fails = 0
    warns = 0

    def ok(msg):
        print(f"  [PASS] [F21] {msg}")

    def fail(msg):
        nonlocal fails
        fails += 1
        print(f"  [FAIL] [F21] {msg}")

    def warn(msg):
        nonlocal warns
        warns += 1
        print(f"  [WARN] [F21] {msg}")

    print(f">> F21 [21]: Live Production Truth Gate (3-Pillar) -> {base}")

    # F21.1 Anti-Soft-200 JS MIME & 911/Google Meet payload check
    js_url = f"{base}/assets/wolf_human_loop.js"
    code, ctype, _, body = fetch(js_url)
    head_snip = body.lstrip()[:20].lower()
    if code != 200:
        fail(f"JS asset HTTP {code}: {js_url}")
    elif "text/html" in ctype or head_snip.startswith("<!doctype") or head_snip.startswith("<html"):
        fail(f"SOFT-200 HTML SPOOF on JS asset! content-type='{ctype}' (stale edge / SPA fallback)")
    elif "tel:911" not in body.lower() or "google meet" not in body.lower():
        fail("Live wolf_human_loop.js missing 911 or Google Meet safeguard")
    else:
        ok(f"JS MIME & payload verified ({ctype}, {len(body)}B, 911 + Google Meet active)")

    # F21.2 Three-Pillar & Memorial route distinctness
    home_code, _, _, home_body = fetch(f"{base}/")
    home_title = extract_title(home_body)
    if home_code != 200:
        fail(f"Pillar 1 Homepage (/) HTTP {home_code}")
    else:
        ok(f"Pillar 1 Homepage (/) HTTP 200 | title='{home_title[:52]}'")

    pillar_checks = [
        ("/memorial.html", "Pillar 1 Memorial", ("christi", "family hall", "eternal flame")),
        ("/marketplace.html", "Pillar 2 Marketplace", ("steel daddies", "bay", "marketplace")),
        ("/apps/dj/", "Pillar 3 Dark Jester", ("dark jester", "citadel", "studio", "dj")),
    ]
    for path, label, keywords in pillar_checks:
        c, _, _, b = fetch(f"{base}{path}")
        t = extract_title(b)
        low = b.lower()
        if c != 200:
            fail(f"{label} ({path}) HTTP {c}")
        elif t and home_title and t == home_title:
            fail(f"{label} ({path}) HIJACKED by homepage fallback (title='{t[:52]}')")
        elif not any(k in low for k in keywords):
            fail(f"{label} ({path}) missing expected content markers (title='{t[:52]}')")
        else:
            ok(f"{label} ({path}) distinct & verified | title='{t[:52]}'")

    # F21.3 True 404 Canary (catch silent SPA fallback masking missing files as HTTP 200)
    can_code, can_ct, _, can_body = fetch(f"{base}/wolf-f21-canary-nonexistent-9999")
    if can_code == 404:
        ok("True HTTP 404 canary verified (no silent SPA 200 masking)")
    elif can_code == 200 and ("<!doctype" in can_body.lower()[:60] or "text/html" in can_ct):
        fail("SPA FALLBACK TRAP: bogus path returned HTTP 200 HTML (masks missing files!)")
    else:
        warn(f"Unexpected canary response: HTTP {can_code} ({can_ct})")

    # F21.4 Live build_manifest.json cryptographic tree_fingerprint parity
    man_code, man_ct, _, man_body = fetch(f"{base}/build_manifest.json")
    if man_code != 200 or "text/html" in man_ct or man_body.lstrip().startswith("<"):
        fail(f"Live /build_manifest.json missing or HTML-spoofed (HTTP {man_code}, {man_ct})")
    else:
        try:
            live_man = json.loads(man_body)
            local_fp, local_files = compute_local_fingerprint()
            live_fp = live_man.get("tree_fingerprint", "")
            if live_fp != local_fp:
                drifted = [
                    k for k, v in local_files.items()
                    if (live_man.get("files") or {}).get(k) != v
                ]
                fail(f"STALE DEPLOY: live fingerprint={live_fp!r} != local {local_fp!r} (drift: {', '.join(drifted) or 'manifest'})")
            else:
                ok(f"Live cryptographic parity LOCKED: tree_fingerprint={live_fp} (built {live_man.get('built_utc')})")
        except Exception as e:
            fail(f"Malformed live /build_manifest.json: {e}")

    verdict = "GREEN" if fails == 0 else "RED"
    print(f"F21 VERDICT ({base}): {verdict} ({fails} FAIL, {warns} WARN)\n")
    return 0 if fails == 0 else 1


def main():
    p = argparse.ArgumentParser(description="W.O.L.F. F21 Live Production Truth Gate (3-Pillar)")
    p.add_argument("--url", default="https://warriorsoflightbeastmode.com", help="Live base URL to verify")
    p.add_argument("--stamp", action="store_true", help="Write/refresh build_manifest.json from current tree")
    args = p.parse_args()

    if args.stamp:
        write_manifest()
        if "--url" not in sys.argv:
            return 0
    return run_live_audit(args.url)


if __name__ == "__main__":
    sys.exit(main())
