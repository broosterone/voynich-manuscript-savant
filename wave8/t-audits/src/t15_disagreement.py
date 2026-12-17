#!/usr/bin/env python3
"""T15 - ZL/IT disagreement concentration (DECISIVE_TESTS.md section 5).

Pair ZL and IT lines on (page, line); AGREE = identical token lists, DISAGREE
otherwise. Delta_dep and F7b are computed per subset on ZL (and IT as a check).
Concentration ratio r = Delta(DISAGREE) / Delta(AGREE) with a line bootstrap CI,
a random-split null, and a length-bucket secondary analysis.

Writes ../data/t15_disagreement.json. Read-only on all inputs.
"""
import json
import os

import numpy as np

import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "t15_disagreement.json")
NPERM = 999
BOOT = 200
NPERM_BOOT = 19
NSPLIT = 100


def agree(zl_tokens, it_tokens):
    return zl_tokens == it_tokens


def delta_fast(lines, nperm, rng):
    a, b, lid = C.dep_pairs(lines)
    if len(a) < 10:
        return float("nan")
    x, kx = C.encode(a)
    y, ky = C.encode(b)
    k = max(kx, ky)
    obs = C.mi_codes(x, y, k, k)
    null = np.empty(nperm)
    for i in range(nperm):
        yp = C.permute_within_groups(rng, lid, y)
        null[i] = C.mi_codes(x, yp, k, k)
    return float(obs - null.mean())


def ratio_ci(sub1, sub2, draws, seed):
    """Bootstrap ratio Delta(sub1)/Delta(sub2) with a small permutation null."""
    rng = np.random.default_rng(seed)
    v1 = np.empty(draws)
    v2 = np.empty(draws)
    for t in range(draws):
        b1 = [sub1[i] for i in rng.integers(0, len(sub1), len(sub1))]
        b2 = [sub2[i] for i in rng.integers(0, len(sub2), len(sub2))]
        v1[t] = delta_fast(b1, NPERM_BOOT, rng)
        v2[t] = delta_fast(b2, NPERM_BOOT, rng)
    r = v1 / v2
    r = r[np.isfinite(r)]
    return np.percentile(r, [0.5, 99.5]).tolist(), float(np.mean(r))


def main():
    zl = C.load_tokens("ZL")
    it = C.load_tokens("IT")
    allowed = C.eva_allowed()

    # pair all lines on (page, line), keep P lines for the primary analysis
    zlmap = {(r["page"], r["line"]): r for r in zl}
    itmap = {(r["page"], r["line"]): r for r in it}
    keys = sorted(set(zlmap) & set(itmap))
    paired = [k for k in keys if C.is_paragraph(zlmap[k]) and C.is_paragraph(itmap[k])]
    n_agree = sum(agree(zlmap[k]["tokens"], itmap[k]["tokens"]) for k in paired)

    def subset(flag):
        recs = [zlmap[k] for k in paired if agree(zlmap[k]["tokens"], itmap[k]["tokens"]) == flag]
        return C.token_lines(recs, C.eva_greedy, allowed, True, 1)

    out = {"n_paired_lines": len(paired), "n_agree": int(n_agree),
           "agree_rate": n_agree / len(paired)}
    for flag, nm in ((True, "AGREE"), (False, "DISAGREE")):
        lines = subset(flag)
        d = C.sdep(lines, nperm=NPERM)
        f = C.f7b(lines)
        out[nm] = {"delta": d, "f7b": f, "mean_line_len": float(np.mean([len(l) for l in lines]))}
        print(nm, "pairs", d["n_pairs"], "delta", round(d["delta"], 4),
              "f7b", round(f["nmi"], 5), "se", round(f["se"], 5), flush=True)

    r_point = out["DISAGREE"]["delta"]["delta"] / out["AGREE"]["delta"]["delta"]
    ci, mean = ratio_ci(subset(False), subset(True), BOOT, C.SEED)
    conc = (r_point >= 2) and (ci[0] > 1)
    notconc = (r_point <= 1.5) or (ci[0] <= 1 <= ci[1])
    out["ratio_dep"] = {"r": r_point, "ci99": ci, "boot_mean": mean,
                        "verdict": "concentrated" if conc else ("not concentrated" if notconc else "ambiguous")}

    # F7b ratio with line bootstrap
    rng = np.random.default_rng(C.SEED)
    subA, subD = subset(True), subset(False)
    fa = np.empty(BOOT)
    fd = np.empty(BOOT)
    for t in range(BOOT):
        fa[t] = C.f7b([subA[i] for i in rng.integers(0, len(subA), len(subA))])["nmi"]
        fd[t] = C.f7b([subD[i] for i in rng.integers(0, len(subD), len(subD))])["nmi"]
    rf = out["DISAGREE"]["f7b"]["nmi"] / out["AGREE"]["f7b"]["nmi"]
    out["ratio_f7b"] = {"r": rf,
                        "ci99": np.percentile(fd / fa, [0.5, 99.5]).tolist()}

    # random-split null of the ratio (same sizes)
    all_lines = C.token_lines([zlmap[k] for k in paired], C.eva_greedy, allowed, True, 1)
    nD = len(subD)
    rng = np.random.default_rng(C.SEED + 1)
    null = []
    for t in range(NSPLIT):
        idx = rng.permutation(len(all_lines))
        s1 = [all_lines[i] for i in idx[:nD]]
        s2 = [all_lines[i] for i in idx[nD:]]
        d1 = delta_fast(s1, NPERM_BOOT, rng)
        d2 = delta_fast(s2, NPERM_BOOT, rng)
        if d2 > 0:
            null.append(d1 / d2)
    null = np.array(null)
    out["random_split_null"] = {
        "median": float(np.median(null)),
        "p99": float(np.percentile(null, 99)),
        "observed_percentile": float((null < r_point).mean() * 100),
    }

    # length-bucket secondary analysis
    buckets = [(2, 4), (5, 7), (8, 10), (11, 999)]
    out["length_buckets"] = {}
    for flag, nm in ((True, "AGREE"), (False, "DISAGREE")):
        lines = subset(flag)
        out["length_buckets"][nm] = {}
        rng = np.random.default_rng(C.SEED)
        for lo, hi in buckets:
            sel = [l for l in lines if lo <= len(l) <= hi]
            if len(sel) >= 20:
                out["length_buckets"][nm]["%d-%d" % (lo, hi)] = {
                    "n_lines": len(sel), "delta": delta_fast(sel, 199, rng)}
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)
    print("ratio_dep", out["ratio_dep"])
    print("ratio_f7b", out["ratio_f7b"])


if __name__ == "__main__":
    main()
