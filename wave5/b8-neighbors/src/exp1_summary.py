#!/usr/bin/env python3
"""Summarize Experiment 1: gains, class capture and fold-level t-tests.

Writes data/exp1_summary.json and prints a table.
"""
import json

import numpy as np
from scipy import stats

D = json.load(open("data/exp1_results.json"))


def paired(a, b):
    d = np.array(a) - np.array(b)
    t = stats.ttest_1samp(d, 0.0, alternative="greater")
    return float(d.mean()), float(t.pvalue)


def round_vals(v, n=4):
    return [round(x, n) for x in v]


out = {}
print(f"{'corpus':7s} {'M0':>7s} {'M1':>7s} {'M2':>7s} {'M4':>7s} {'G':>7s} {'p(G)':>8s} "
      f"{'C':>6s} {'G2':>7s} {'p(G2)':>8s} {'Gshuf':>7s}")
for name in D:
    f = D[name]["full"]
    s = D[name]["shuffled"]
    m0 = f["M0"]["bits"]
    m1 = f["M1"]["bits"]
    m2 = f["M2"]["bits"]
    m4 = f["M4"]["bits"]
    g, pg = paired(f["M0"]["per_fold"], f["M1"]["per_fold"])
    c = (m0 - m2) / g if g > 0 else None
    g2, pg2 = paired(f["M1p2"]["per_fold"], f["M4"]["per_fold"])
    gs = s["M0"]["bits"] - s["M1"]["bits"]
    out[name] = {"M0": m0, "M1": m1, "M2": m2, "M4": m4, "M1p2": f["M1p2"]["bits"],
                 "G": g, "p_G": pg, "C": c, "G2": g2, "p_G2": pg2, "G_shuffled": gs,
                 "ppl": {k: 2 ** f[k]["bits"] for k in ["M0", "M1", "M2", "M4"]},
                 "fold_bits": {k: round_vals(f[k]["per_fold"]) for k in ["M0", "M1", "M2", "M4", "M1p2"]},
                 "lambda": {k: f[k].get("lambda") for k in ["M1", "M2", "M4"]}}
    cs = f"{c:6.2f}" if c is not None else "   n/a"
    p2 = f"{pg2:8.2g}" if pg2 is not None and not np.isnan(pg2) else "     n/a"
    print(f"{name:7s} {m0:7.3f} {m1:7.3f} {m2:7.3f} {m4:7.3f} {g:7.3f} {pg:8.2g} "
          f"{cs} {g2:7.3f} {p2} {gs:7.3f}")

# cross-corpus Welch comparisons of G (D4)
print()
for a in ["ZL", "IT"]:
    for b in ["LATIN", "TIMM", "NAIBBE"]:
        ga = np.array(D[a]["full"]["M0"]["per_fold"]) - np.array(D[a]["full"]["M1"]["per_fold"])
        gb = np.array(D[b]["full"]["M0"]["per_fold"]) - np.array(D[b]["full"]["M1"]["per_fold"])
        t = stats.ttest_ind(ga, gb, equal_var=False, alternative="greater")
        out.setdefault("cross", {})[f"{a}-{b}"] = {
            "diff": float(ga.mean() - gb.mean()), "p_welch": float(t.pvalue)}
        print(f"G({a})-G({b}) = {ga.mean() - gb.mean():+.3f} bits, Welch p={t.pvalue:.2g}")

with open("data/exp1_summary.json", "w") as fh:
    json.dump(out, fh, indent=1)
