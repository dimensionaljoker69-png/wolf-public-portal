#!/usr/bin/env python3
"""W.O.L.F. Sky Sentinel topology, cadence, and null-model auditor.

Signature: 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_records_with_meta(payload: Any) -> tuple[list[dict[str, Any]], str]:
    keys = (
        "detections", "alerts", "events", "sources", "items", "entries",
        "targets", "anomalies", "transients", "observations", "records", "sky_objects",
    )
    if isinstance(payload, dict):
        for key in keys:
            val = payload.get(key)
            if isinstance(val, list):
                recs = [x for x in val if isinstance(x, dict)]
                if recs:
                    return recs, f"list:{key}"
            elif isinstance(val, dict):
                recs = []
                for k, v in val.items():
                    if isinstance(v, dict):
                        row = dict(v)
                        row.setdefault("target_id", k)
                        recs.append(row)
                if recs:
                    return recs, f"dict:{key}"
        for k, v in payload.items():
            if isinstance(v, dict):
                recs, mode = extract_records_with_meta(v)
                if recs:
                    return recs, f"{k}->{mode}"
    elif isinstance(payload, list):
        recs = [x for x in payload if isinstance(x, dict)]
        if recs:
            return recs, "list:root"
    return [], "none"


def extract_records(payload: Any) -> list[dict[str, Any]]:
    recs, _ = extract_records_with_meta(payload)
    return recs


def to_unit_vec(ra_deg: float, dec_deg: float) -> tuple[float, float, float]:
    ra = math.radians(ra_deg)
    dec = math.radians(dec_deg)
    cos_dec = math.cos(dec)
    return (cos_dec * math.cos(ra), cos_dec * math.sin(ra), math.sin(dec))


def angular_sep_deg(v1: tuple[float, float, float], v2: tuple[float, float, float]) -> float:
    dot = max(-1.0, min(1.0, v1[0] * v2[0] + v1[1] * v2[1] + v1[2] * v2[2]))
    return math.degrees(math.acos(dot))


def connected_components(n: int, edges: set[tuple[int, int]]) -> tuple[int, int]:
    adj: dict[int, list[int]] = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen = [False] * n
    comps = 0
    largest = 0
    for i in range(n):
        if seen[i]:
            continue
        comps += 1
        stack = [i]
        seen[i] = True
        size = 0
        while stack:
            cur = stack.pop()
            size += 1
            for nxt in adj[cur]:
                if not seen[nxt]:
                    seen[nxt] = True
                    stack.append(nxt)
        if size > largest:
            largest = size
    return comps, largest


def degree_preserving_null_components(
    n: int, edges: set[tuple[int, int]], trials: int = 25, seed: int = 42
) -> dict[str, float]:
    if n == 0 or not edges:
        return {"trials": float(trials), "mean_components": float(n), "z_score": 0.0}
    rng = random.Random(seed)
    edge_list = list(edges)
    obs_comps, _ = connected_components(n, edges)
    counts: list[int] = []
    for _ in range(trials):
        swapped = set(edge_list)
        m = len(edge_list)
        for _ in range(min(m * 2, 2000)):
            i = rng.randrange(m)
            j = rng.randrange(m)
            if i == j:
                continue
            a, b = edge_list[i]
            c, d = edge_list[j]
            if len({a, b, c, d}) < 4:
                continue
            e1 = (min(a, c), max(a, c))
            e2 = (min(b, d), max(b, d))
            if e1 != e2 and e1 not in swapped and e2 not in swapped:
                swapped.discard((min(a, b), max(a, b)))
                swapped.discard((min(c, d), max(c, d)))
                swapped.add(e1)
                swapped.add(e2)
                edge_list[i], edge_list[j] = e1, e2
        c_cnt, _ = connected_components(n, swapped)
        counts.append(c_cnt)
    mean_c = sum(counts) / len(counts)
    var_c = sum((x - mean_c) ** 2 for x in counts) / len(counts)
    std_c = math.sqrt(var_c)
    z = (obs_comps - mean_c) / std_c if std_c > 1e-9 else 0.0
    return {
        "trials": float(trials),
        "observed_components": float(obs_comps),
        "mean_components": round(mean_c, 3),
        "std_components": round(std_c, 3),
        "z_score": round(z, 3),
    }


def cadence_diagnostics(records: list[dict[str, Any]]) -> dict[str, Any]:
    ts_vals: list[float] = []
    for r in records:
        for k in ("ts", "timestamp", "epoch_s", "mjd", "time_utc"):
            v = r.get(k)
            if isinstance(v, (int, float)) and math.isfinite(v):
                ts_vals.append(float(v))
                break
            if isinstance(v, str):
                try:
                    dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
                    ts_vals.append(dt.timestamp())
                    break
                except ValueError:
                    pass
    if len(ts_vals) < 3:
        return {"samples": len(ts_vals), "dominant_deltas_s": [], "jitter_flag": False}
    ts_vals.sort()
    deltas = [round(ts_vals[i + 1] - ts_vals[i], 1) for i in range(len(ts_vals) - 1) if ts_vals[i + 1] > ts_vals[i]]
    top = Counter(deltas).most_common(5)
    jitter_flag = any(cnt >= max(3, len(deltas) // 4) and delta > 0 for delta, cnt in top)
    return {"samples": len(ts_vals), "dominant_deltas_s": top, "jitter_flag": jitter_flag}


def audit_telemetry(path: Path, radius_deg: float = 5.0, max_nodes: int = 400) -> dict[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    records = extract_records(raw)
    sampled = records[:max_nodes]

    coords: list[tuple[float, float, float]] = []
    missing_sigma = 0
    missing_mask = 0
    for r in sampled:
        ra = r.get("ra_deg", r.get("ra"))
        dec = r.get("dec_deg", r.get("dec"))
        if isinstance(ra, (int, float)) and isinstance(dec, (int, float)):
            coords.append(to_unit_vec(float(ra), float(dec)))
        if r.get("uncertainty_sigma") is None and r.get("sigma") is None:
            missing_sigma += 1
        if r.get("mask_flag") is None and r.get("masked") is None:
            missing_mask += 1

    edges: set[tuple[int, int]] = set()
    n = len(coords)
    for i in range(n):
        vi = coords[i]
        for j in range(i + 1, n):
            if angular_sep_deg(vi, coords[j]) <= radius_deg:
                edges.add((i, j))

    comps, largest = connected_components(n, edges)
    null_stats = degree_preserving_null_components(n, edges)
    cadence = cadence_diagnostics(records)

    header = raw if isinstance(raw, dict) else {}
    return {
        "audited_at_utc": datetime.now(timezone.utc).isoformat(),
        "file": str(path),
        "sha256": sha256_file(path),
        "schema": header.get("schema"),
        "generated_utc": header.get("generated_utc"),
        "now_mjd": header.get("now_mjd"),
        "site": header.get("site"),
        "analysis_summary": header.get("analysis_summary"),
        "record_count_total": len(records),
        "sampled_for_graph": n,
        "radius_deg": radius_deg,
        "edge_count": len(edges),
        "connected_components": comps,
        "largest_component": largest,
        "null_model_h0": null_stats,
        "cadence": cadence,
        "blind_spot_flags": {
            "missing_uncertainty_sigma_in_sample": missing_sigma,
            "missing_mask_flag_in_sample": missing_mask,
        },
    }


def build_human_explanations(report: dict[str, Any]) -> dict[str, str]:
    n = report.get("sampled_for_graph", 0)
    edges = report.get("edge_count", 0)
    comps = report.get("connected_components", 0)
    largest = report.get("largest_component", 0)
    radius = report.get("radius_deg", 5.0)
    blind = report.get("blind_spot_flags", {})
    miss_sig = blind.get("missing_uncertainty_sigma_in_sample", 0)
    miss_mask = blind.get("missing_mask_flag_in_sample", 0)
    top = (report.get("analysis_summary") or {}).get("top_anomaly") or {}

    blind_note = (
        f"Blind-spot warning: {miss_sig}/{n} lack uncertainty_sigma and {miss_mask}/{n} lack mask_flag, "
        "so apparent clusters may reflect missing error bars or sky masks rather than real filaments."
        if n else "No records were extracted; treat topology metrics as unpopulated, not a clean sky."
    )
    return {
        "topology": (
            f"At a {radius} deg sky radius, {n} sampled targets formed {edges} proximity links across "
            f"{comps} components (largest cluster: {largest})."
        ),
        "null_model": (
            "Degree-preserving null checks compare observed clustering against randomized rewirings "
            "so pipeline artifacts are less likely to pass as structure."
        ),
        "blind_spots": blind_note,
        "top_anomaly": (
            f"Top triage item {top.get('target_id', 'n/a')} ({top.get('physical_regime', 'n/a')}, "
            f"{top.get('actionability_tier', 'n/a')}) marks a review priority, not confirmed physics."
            if top else "No top anomaly summary present."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Sky Sentinel telemetry topology and cadence.")
    parser.add_argument(
        "--input",
        default=str(Path.home() / "git_prod/Zeus/apps/sky_sentinel/telemetry.json"),
        help="Path to telemetry.json",
    )
    parser.add_argument(
        "--out",
        default=str(Path.home() / "git_prod/Zeus/apps/sky_sentinel/topo_audit_receipt.json"),
        help="Output receipt path",
    )
    parser.add_argument("--radius-deg", type=float, default=5.0)
    parser.add_argument("--max-nodes", type=int, default=400)
    args = parser.parse_args()

    inp = Path(args.input)
    if not inp.exists():
        print(f"ERROR: missing telemetry file: {inp}", file=sys.stderr)
        return 2

    report = audit_telemetry(inp, radius_deg=args.radius_deg, max_nodes=args.max_nodes)
    out = Path(args.out)
    report["human_explanations"] = build_human_explanations(report)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
