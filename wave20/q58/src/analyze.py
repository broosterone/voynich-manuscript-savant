#!/usr/bin/env python3
"""Q58 Experiment A analysis: evaluate the pre-registered checks P0-P3'."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import metrics

BASE = HERE.parent
DATA = BASE / "data"
FEATURES = metrics.FEATURES
ORDER_FREE = ["F1_h2", "F2_Hword", "F3_zipf", "F6_edge", "F8_hapax", "F9_h1", "F10_mean_len"]
ORDER_BASED = ["F4_mi_within", "F5_mi_break", "F7_pos_nmi"]
INDEP = ["LATIN", "HOM", "NOM", "VIG", "TRANS", "NAIBBE", "TIMM", "RUGG"]


def main():
    d = json.loads((DATA / "audit_results.json").read_text())
    ids = ["ZL", "IT", "LATIN", "HOM", "NOM", "VIG", "TRANS", "NAIBBE", "TIMM", "RUGG"]
    ids = [c for c in ids if f"{c}|R0" in d]
    checks = {}

    # P0 implementation check
    p0 = (2.18 <= d["ZL|R0"]["F1_h2"] <= 2.23 and 0.16 <= d["ZL|R0"]["F4_mi_within"] <= 0.20
          and 0.008 <= d["ZL|R0"]["F7_pos_nmi"] <= 0.016
          and 2.18 <= d["IT|R0"]["F1_h2"] <= 2.24 and 0.14 <= d["IT|R0"]["F4_mi_within"] <= 0.19)
    checks["P0"] = {"pass": bool(p0),
                    "ZL": [d["ZL|R0"]["F1_h2"], d["ZL|R0"]["F4_mi_within"], d["ZL|R0"]["F7_pos_nmi"]],
                    "IT": [d["IT|R0"]["F1_h2"], d["IT|R0"]["F4_mi_within"]]}

    # P1 invariance
    p1_rows = []
    for c in ids:
        for reg in ("R1", "R2"):
            for f in ORDER_FREE:
                delta = d[f"{c}|{reg}"][f] - d[f"{c}|R0"][f]
                tol = 0.002 if f == "F6_edge" else 1e-6
                p1_rows.append({"corpus": c, "regime": reg, "feature": f,
                                "delta": delta, "tol": tol, "pass": abs(delta) <= tol})
    checks["P1"] = {"pass": all(x["pass"] for x in p1_rows),
                    "max_abs_delta": max(abs(x["delta"]) for x in p1_rows),
                    "failures": [x for x in p1_rows if not x["pass"]]}

    # P2 collapse
    p2_rows = []
    for c in ids:
        for reg in ("R1", "R2"):
            x = d[f"{c}|{reg}"]
            ok = abs(x["F4_mi_within"]) <= 0.02 and abs(x["F5_mi_break"]) <= 0.02 and x["F7_pos_nmi"] <= 0.0025
            p2_rows.append({"corpus": c, "regime": reg,
                            "F4": x["F4_mi_within"], "F5": x["F5_mi_break"],
                            "F7": x["F7_pos_nmi"], "pass": bool(ok)})
    checks["P2"] = {"pass": all(x["pass"] for x in p2_rows),
                    "failures": [x for x in p2_rows if not x["pass"]],
                    "max_F4": max(abs(x["F4"]) for x in p2_rows),
                    "max_F5": max(abs(x["F5"]) for x in p2_rows),
                    "max_F7": max(x["F7"] for x in p2_rows)}

    # P3 decomposition
    def outside(corpus, f, reg):
        vals = [d[f"{c}|{reg}"][f] for c in INDEP if f"{c}|{reg}" in d]
        lo, hi = min(vals), max(vals)
        v = d[f"{corpus}|{reg}"][f]
        return (v < lo or v > hi), v, lo, hi

    p3 = {}
    for f in FEATURES:
        oz, vz, lo, hi = outside("ZL", f, "R0")
        oi, vi, lo2, hi2 = outside("IT", f, "R0")
        oz2, vz2, _, _ = outside("ZL", f, "R2")
        oi2, vi2, _, _ = outside("IT", f, "R2")
        p3[f] = {"outside_R0_both": bool(oz and oi), "ZL": vz, "IT": vi,
                 "range_R0": [lo, hi], "outside_R2_both": bool(oz2 and oi2),
                 "ZL_R2": vz2, "IT_R2": vi2}
    was = {f for f in FEATURES if p3[f]["outside_R0_both"]}
    stays = {f for f in FEATURES if p3[f]["outside_R2_both"]}
    checks["P3"] = {"outside_R0": sorted(was), "outside_R2": sorted(stays),
                    "core_claim": "the order-based outside features (F4,F7 subset) fall inside under R2, the order-free ones stay outside",
                    "core_pass": bool(all(not p3[f]["outside_R2_both"] for f in was if f in ORDER_BASED)
                                      and all(p3[f]["outside_R2_both"] for f in was if f in ORDER_FREE)),
                    "detail": p3}

    # P3' multiset profile at R2
    mat = np.array([[d[f"{c}|R2"][f] for f in ORDER_FREE] for c in ids])
    mu, sd = mat.mean(0), mat.std(0)
    sd[sd == 0] = 1.0
    z = (mat - mu) / sd
    zi = ids.index("ZL")
    dist = {c: float(np.linalg.norm(z[zi] - z[ids.index(c)])) for c in ids if c not in ("ZL", "IT")}
    nearest = min(dist, key=dist.get)
    checks["P3p"] = {"pass": nearest in ("NAIBBE", "RUGG"), "nearest": nearest,
                     "distances": dict(sorted(dist.items(), key=lambda kv: kv[1]))}

    (DATA / "checks.json").write_text(json.dumps(checks, indent=1))
    print(json.dumps({k: (v.get("pass"), v.get("core_pass"), v.get("nearest"))
                      for k, v in checks.items()}, indent=1))
    print("P3 outside R0:", sorted(was), "outside R2:", sorted(stays))


if __name__ == "__main__":
    main()
