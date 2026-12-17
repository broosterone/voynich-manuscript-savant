#!/usr/bin/env python3
"""Q12 power calibration (PRE-REGISTRATION.md, 'Calibration').

Injects a whole-line shift mechanism into the real geometry and measures how
often the pre-registered test rejects.  Vectorised with numpy.

Run: python3 src/calibrate.py [--sims N]
Writes data/calibration.json
"""
import argparse, json, math, sys
import numpy as np
sys.path.insert(0, "src")
import q12lib as Q

DELTAS = np.array([-36, -24, -12, 0, 12, 24, 36], float)

def site_arrays(lines, tall):
    sites = []
    for tl in tall:
        L = lines.get((tl["page"], tl["line"]))
        if not Q.is_prose(L) or L.marker != "+":
            continue
        up = Q.paragraph_neighbour(lines, L, -1)
        dn = Q.paragraph_neighbour(lines, L, +1)
        if not (Q.is_prose(up) and Q.is_prose(dn)):
            continue
        x = 0.5 * (tl["x0"] + tl["x1"])
        ru = Q.documented_run(up, x, image=tl["image"])
        rd = Q.documented_run(dn, x, image=tl["image"])
        if ru is None or rd is None:
            continue
        sites.append((tl["page"], tl["line"], x, ru, rd))
    return sites

def gap_lists(runs, nmax):
    gaps = np.zeros((len(runs), nmax, 2))
    count = np.zeros(len(runs), int)
    for i, run in enumerate(runs):
        g = [(a["ink"][2], b["ink"][0]) for a, b in zip(run, run[1:]) if b["ink"][0] > a["ink"][2]]
        count[i] = len(g)
        for j, (a, b) in enumerate(g):
            gaps[i, j] = (a, b)
    return gaps, count

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=1000)
    ap.add_argument("--flips", type=int, default=199)
    ap.add_argument("--rates", type=str, default="0,0.05,0.1,0.25,0.5")
    args = ap.parse_args()
    rng = np.random.default_rng(20261216)

    lines = Q.load_lines()
    tall = Q.load_tall_letters()
    raw = site_arrays(lines, tall)
    n = len(raw)
    pages = sorted({s[0] for s in raw})
    page_idx = {p: i for i, p in enumerate(pages)}
    pi = np.array([page_idx[s[0]] for s in raw])
    line_ids = sorted({(s[0], s[1]) for s in raw})
    li_idx = {k: i for i, k in enumerate(line_ids)}
    li = np.array([li_idx[(s[0], s[1])] for s in raw])
    x = np.array([s[2] for s in raw])
    nmax = max(max(len(s[3]), len(s[4])) for s in raw) - 1
    gu, cu = gap_lists([s[3] for s in raw], nmax)
    gd, cd = gap_lists([s[4] for s in raw], nmax)
    su = np.array([s[3][0]["ink"][0] for s in raw]); eu = np.array([s[3][-1]["ink"][2] for s in raw])
    sd = np.array([s[4][0]["ink"][0] for s in raw]); ed = np.array([s[4][-1]["ink"][2] for s in raw])
    n_lines = len(line_ids)
    line_of = li
    pages_n = len(pages)

    def blank(gaps, count, xx):
        lo = xx - 10.0; hi = xx + 10.0
        g0 = gaps[..., 0]; g1 = gaps[..., 1]
        cov = np.clip(np.minimum(hi[:, None], g1) - np.maximum(lo[:, None], g0), 0, None)
        mask = np.arange(gaps.shape[1])[None, :] < count[:, None]
        return cov.sum(1) / 20.0

    def valid(xx, start, end):
        return (xx - 55 >= start) & (xx + 55 <= end)

    def prec(xx, gaps, count, start, end):
        ok = valid(xx, start, end)
        b0 = blank(gaps, count, xx)
        bm = blank(gaps, count, xx - 45)
        bp = blank(gaps, count, xx + 45)
        return np.where(ok, b0 - 0.5 * (bm + bp), np.nan)

    def run_sim(r_opt):
        # vectorised optimisation: P_up for each delta
        scores = np.full((n_lines, len(DELTAS)), np.nan)
        for j, d in enumerate(DELTAS):
            pu = prec(x + d, gu, cu, su, eu)
            # mean per line ignoring nan
            sums = np.bincount(line_of, weights=np.nan_to_num(pu, nan=0.0), minlength=n_lines)
            cnts = np.bincount(line_of, weights=(~np.isnan(pu)).astype(float), minlength=n_lines)
            scores[:, j] = np.where(cnts > 0, sums / np.maximum(cnts, 1), np.nan)
        chosen = np.empty(n_lines)
        for l in range(n_lines):
            if r_opt > 0 and rng.random() < r_opt and not np.all(np.isnan(scores[l])):
                chosen[l] = DELTAS[np.nanargmax(scores[l])]
            else:
                chosen[l] = DELTAS[rng.integers(len(DELTAS))]
        xx = x + chosen[line_of]
        pu = prec(xx, gu, cu, su, eu)
        pd = prec(xx, gd, cd, sd, ed)
        D = pu - pd
        ok = ~np.isnan(D)
        S = np.bincount(pi[ok], weights=D[ok], minlength=pages_n)
        T = S.sum()
        denom = math.sqrt((S ** 2).sum())
        Z = T / denom if denom else 0.0
        # sign-flip p with args.flips permutations
        signs = rng.integers(0, 2, size=(args.flips, pages_n)) * 2 - 1
        Tb = signs @ S
        Zb = Tb / denom if denom else np.zeros_like(Tb)
        p = (1 + np.sum(np.abs(Zb) >= abs(Z))) / (args.flips + 1)
        return float(Z), float(p), float(np.mean(D[ok]))

    out = {}
    for r in [float(v) for v in args.rates.split(",")]:
        Zs, ps, means = [], [], []
        for s in range(args.sims):
            Z, p, mD = run_sim(r)
            Zs.append(Z); ps.append(p); means.append(mD)
        ps = np.array(ps); Zs = np.array(Zs)
        out[str(r)] = {"sims": args.sims, "power": float((ps <= 0.01).mean()),
                       "reject05": float((ps <= 0.05).mean()),
                       "mean_Z": float(Zs.mean()), "sd_Z": float(Zs.std()),
                       "mean_D": float(np.mean(means))}
        print(r, out[str(r)], flush=True)
    json.dump(out, open("data/calibration.json", "w"), indent=1)

if __name__ == "__main__":
    main()
