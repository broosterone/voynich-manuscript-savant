"""Q18 runner: text-layer test of the space-above-first-line prediction.

Subcommands:
  primary   - ZL and IT primary statistic, sextile stability, margins, quire 20,
              identical lines, displacement controls
  calibrate - simulation calibration (positive OR=4, null, inverse OR=1/4)
Writes JSON into ../data/.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from q18lib import (CORP, Design, load_lines, make_pairs, p_value, folio_of)

SEED = 20261216
B = 19999


def perm_test(design, m=1.0, B=B, seed=SEED, E_alt=None, chunk=2000):
    rng = np.random.default_rng(seed)
    s_obs = design.score(design.E if E_alt is None else E_alt, m)
    ge = 0
    tot = 0
    ssum = 0.0
    ssq = 0.0
    done = 0
    while done < B:
        b = min(chunk, B - done)
        E_mat = design.permuted_endpoints(rng, b, E_alt=E_alt)
        s = design.scores_many(E_mat, m)
        ge += int(np.sum(s >= s_obs))
        ssum += float(s.sum())
        ssq += float((s ** 2).sum())
        tot += b
        done += b
    p = (1 + ge) / (1 + tot)
    return {"S": s_obs, "p": p, "ge": ge, "B": tot,
            "perm_mean": ssum / tot, "perm_sd": float(np.sqrt(ssq / tot - (ssum / tot) ** 2))}


def stability(design, m=1.0):
    groups = design.sextile_groups()
    gs = design.group_sums(design.E, groups, m)
    total = gs.sum()
    loo = [total - gs[k] for k in range(6)]
    return {"group_sums": [float(x) for x in gs],
            "n_positive": int(np.sum(gs > 0)),
            "loo": [float(x) for x in loo],
            "loo_all_positive": bool(all(x > 0 for x in loo))}


def page_cyclic_shift(design, shift):
    """E of the neighbouring paragraph start on the same page (cyclic)."""
    E_alt = design.E.copy()
    for pg in np.unique(design.page_of_line):
        idx = np.where(design.page_of_line == pg)[0]
        if len(idx) > 1:
            E_alt[idx] = design.E[np.roll(idx, shift)]
    return E_alt


def primary_cmd():
    out = {"data": {}, "design": {}}
    res = {}
    designs = {}
    for fname, name in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")]:
        lines = load_lines(CORP / fname, name)
        pairs = make_pairs(lines)
        d = Design(pairs)
        designs[name] = (lines, pairs, d)
        entry = {"n_pairs": len(pairs), "n_lines_with_sites": d.n_lines,
                 "n_sites": d.n_sites,
                 "n_pf": float(d.g.sum()), "n_k": float(np.sum(d.g == 0))}
        entry["primary_m1"] = perm_test(d, 1.0)
        entry["primary_m1"].update(stability(d, 1.0))
        res[name] = entry

    # margins and continuous, ZL and IT
    for name in ["ZL", "IT"]:
        d = designs[name][2]
        res[name]["margins"] = {}
        for label, m in [("m0", 0.0), ("m2", 2.0), ("m4", 4.0), ("cont", "cont")]:
            res[name]["margins"][label] = perm_test(d, m, B=4999)

    # displacement controls, ZL and IT
    for name in ["ZL", "IT"]:
        d = designs[name][2]
        res[name]["displacement"] = {}
        for label, shift in [("prev", -1), ("next", +1)]:
            E_alt = page_cyclic_shift(d, shift)
            res[name]["displacement"][label] = perm_test(d, 1.0, B=4999, E_alt=E_alt)

    # quire 20 subset
    for name in ["ZL", "IT"]:
        lines, pairs, d = designs[name]
        sub = [(p, l) for (p, l) in pairs if folio_of(l["page"]) and 103 <= folio_of(l["page"]) <= 116]
        ds = Design(sub)
        e = {"n_pairs": len(sub), "n_sites": ds.n_sites}
        e["primary_m1"] = perm_test(ds, 1.0, B=9999)
        e["primary_m1"].update(stability(ds, 1.0))
        res[name]["quire20"] = e

    # identical first lines between ZL and IT
    zl_lines, zl_pairs, zl_d = designs["ZL"]
    it_lines, it_pairs, it_d = designs["IT"]
    it_tokens = {(l["page"], l["lineno"]): tuple(l["tokens"]) for (p, l) in it_pairs}
    ident = [(p, l) for (p, l) in zl_pairs
             if it_tokens.get((l["page"], l["lineno"])) == tuple(l["tokens"])]
    di = Design(ident)
    e = {"n_pairs": len(ident), "n_sites": di.n_sites}
    e["primary_m1"] = perm_test(di, 1.0, B=9999)
    res["ZL"]["identical_lines"] = e

    out["data"] = res
    out["design"] = {"seed": SEED, "B_primary": B,
                     "margin_primary": 1.0, "alpha": 0.005}
    Path(__file__).resolve().parent.parent.joinpath("data").mkdir(exist_ok=True)
    with open(Path(__file__).resolve().parent.parent / "data" / "primary.json", "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


def solve_u(c_vals, K):
    """u such that sum odds_i/(1+odds_i) = K, odds_i = u * 4^{c_i}."""
    if K <= 0:
        return 0.0
    n = len(c_vals)
    if K >= n:
        return 1e6
    lo, hi = 1e-9, 1e6
    for _ in range(200):
        mid = np.sqrt(lo * hi)
        odds = mid * np.power(4.0, c_vals)
        q = odds / (1.0 + odds)
        if q.sum() < K:
            lo = mid
        else:
            hi = mid
    return np.sqrt(lo * hi)


def simulate_labels(design, condition, rng, K):
    """K: fixed per-line target count of p/f (from the real data, never updated)."""
    g = np.zeros(design.n_sites)
    for l in range(design.n_lines):
        sel = design.lid == l
        n = int(sel.sum())
        dd = design.o[sel] - design.E[l]
        c = np.where(dd >= 1.0, 1.0, np.where(dd <= -1.0, -1.0, 0.0))
        if condition == "null":
            q = np.full(n, K[l] / n)
        else:
            exponent = {"positive": 1.0, "inverse": -1.0}[condition]
            u = solve_u(c * exponent, round(K[l]))
            odds = u * np.power(2.0, c * exponent + exponent)
            q = odds / (1.0 + odds)
        g[sel] = (rng.random(n) < q).astype(float)
    return g


def calibrate_cmd():
    npair = 500
    Bsim = 999
    lines = load_lines(CORP / "ZL3b-n.txt", "ZL")
    d = Design(make_pairs(lines))
    rng0 = np.random.default_rng(SEED + 7)
    E_mat = d.permuted_endpoints(rng0, Bsim)
    out = {}
    K = d.G.copy()
    for condition in ["null", "positive", "inverse"]:
        rng = np.random.default_rng(SEED + 100 + {"null": 0, "positive": 1, "inverse": 2}[condition])
        hits = 0
        ps = []
        for r in range(npair):
            g = simulate_labels(d, condition, rng, K)
            d.g = g
            d.G = np.bincount(d.lid, weights=g, minlength=d.n_lines)
            s_obs = d.score(d.E, 1.0)
            s_perm = d.scores_many(E_mat, 1.0)
            p = (1 + int(np.sum(s_perm >= s_obs))) / (1 + Bsim)
            ps.append(p)
            if p <= 0.005 and s_obs > 0:
                hits += 1
        out[condition] = {"rate": hits / npair, "hits": hits, "n": npair,
                          "median_p": float(np.median(ps))}
        print(condition, out[condition], flush=True)
    with open(Path(__file__).resolve().parent.parent / "data" / "calibration.json", "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["primary", "calibrate"])
    a = ap.parse_args()
    if a.cmd == "primary":
        primary_cmd()
    else:
        calibrate_cmd()
