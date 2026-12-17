#!/usr/bin/env python3
"""E1 bounds: simulation-based power analysis for S_edge and S_dep.

See ../PRE-REGISTRATION.md. Reference size 38,000 words, ZL marginals,
alpha = 0.01 one-sided, target power 0.80.
"""
from __future__ import annotations

import argparse
import json

import numpy as np

from vstats import load_tokens_jsonl, edge_data, dep_data, encode_pairs, mi_counts


def marginals(lines, kind):
    if kind == "edge":
        f, l, b = edge_data(lines)
        x, y, k = encode_pairs(f, l)
        pf = np.bincount(x, minlength=k).astype(float)
        pl = np.bincount(y, minlength=k).astype(float)
        lengths = np.array([len(w) for line in lines for w in line])
    else:
        a, b, g = dep_data(lines)
        x, y, k = encode_pairs(a, b)
        pf = np.bincount(x, minlength=k).astype(float)
        pl = np.bincount(y, minlength=k).astype(float)
        lengths = np.array([len(line) for line in lines])
    return pf / pf.sum(), pl / pl.sum(), lengths, k


def mixture_mi(lam, pf, pl):
    """MI in bits of q(l|f) = (1-lam) pl + lam * 1{l=f}, copy only where pl[f] > 0."""
    total = 0.0
    for i, pi in enumerate(pf):
        if pi == 0:
            continue
        q = (1.0 - lam) * pl
        if pl[i] > 0:
            q[i] += lam
        mask = q > 0
        total += pi * float(np.sum(q[mask] * np.log2(q[mask] / pl[mask])))
    return total


def solve_lambda(target, pf, pl, tol=1e-7):
    lo, hi = 0.0, 1.0
    if mixture_mi(hi, pf, pl) < target:
        return 1.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if mixture_mi(mid, pf, pl) < target:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return 0.5 * (lo + hi)


def sample_mixture(rng, pf, pl, lam, n):
    f = rng.choice(len(pf), size=n, p=pf)
    l = rng.choice(len(pl), size=n, p=pl)
    copy = (rng.random(n) < lam) & (pl[f] > 0)
    l[copy] = f[copy]
    return f, l


def delta_edge(rng, f, l, buckets, k, n_perm):
    n = len(f)

    def stat(yy):
        total = 0.0
        for b in np.unique(buckets):
            m = buckets == b
            total += (m.sum() / n) * mi_counts(f[m], yy[m], k, k)
        return total

    obs = stat(l)
    null = 0.0
    for _ in range(n_perm):
        yp = l.copy()
        for b in np.unique(buckets):
            idx = np.flatnonzero(buckets == b)
            yp[idx] = l[rng.permutation(idx)]
        null += stat(yp)
    return obs - null / n_perm


def delta_dep(rng, a, b, groups, k, n_perm):
    def stat(yy):
        return mi_counts(a, yy, k, k)

    obs = stat(b)
    null = 0.0
    for _ in range(n_perm):
        order = np.argsort(groups + rng.random(len(b)), kind="stable")
        null += stat(b[order])
    return obs - null / n_perm


def simulate_null(rng, kind, pf, pl, lengths, k, n_words, n_rep, n_perm):
    vals = []
    if kind == "edge":
        length_p = np.bincount(lengths, minlength=lengths.max() + 1).astype(float)
        length_p /= length_p.sum()
        vals_grid = np.arange(len(length_p))
        for _ in range(n_rep):
            wl = rng.choice(vals_grid, size=n_words, p=length_p)
            keep = wl >= 3
            f, l = sample_mixture(rng, pf, pl, 0.0, int(keep.sum()))
            buckets = np.minimum(wl[keep], 8)
            vals.append(delta_edge(rng, f, l, buckets, k, n_perm))
    else:
        # ZL-like line structure: cycle ZL line lengths to n_words
        reps = int(np.ceil(n_words / lengths.sum()))
        seq = np.tile(lengths, reps)
        seq = seq[np.cumsum(seq) <= n_words]
        groups = np.repeat(np.arange(len(seq)), np.maximum(seq - 1, 0))
        n_pairs = len(groups)
        for _ in range(n_rep):
            a, b = sample_mixture(rng, pf, pl, 0.0, n_pairs)
            vals.append(delta_dep(rng, a, b, groups, k, n_perm))
    return np.array(vals)


def simulate_power(rng, kind, pf, pl, lengths, k, n_words, targets, n_rep, n_perm, threshold):
    out = {}
    if kind == "edge":
        length_p = np.bincount(lengths, minlength=lengths.max() + 1).astype(float)
        length_p /= length_p.sum()
        vals_grid = np.arange(len(length_p))
        wl = rng.choice(vals_grid, size=n_words, p=length_p)
        keep = wl >= 3
        buckets = np.minimum(wl[keep], 8)
        n = int(keep.sum())
    else:
        reps = int(np.ceil(n_words / lengths.sum()))
        seq = np.tile(lengths, reps)
        seq = seq[np.cumsum(seq) <= n_words]
        groups = np.repeat(np.arange(len(seq)), np.maximum(seq - 1, 0))
        n = len(groups)
    for target in targets:
        lam = solve_lambda(target, pf, pl)
        hits = 0
        for _ in range(n_rep):
            if kind == "edge":
                f, l = sample_mixture(rng, pf, pl, lam, n)
                d = delta_edge(rng, f, l, buckets, k, n_perm)
            else:
                a, b = sample_mixture(rng, pf, pl, lam, n)
                d = delta_dep(rng, a, b, groups, k, n_perm)
            hits += d > threshold
        out[target] = {"lambda": lam, "power": hits / n_rep, "n_units": n}
    return out


def mde_from_power(power, targets):
    for i, t in enumerate(targets):
        if power[t]["power"] >= 0.8:
            if i == 0:
                return targets[0], "le"
            p0, p1 = power[targets[i - 1]]["power"], power[t]["power"]
            t0, t1 = targets[i - 1], t
            frac = (0.8 - p0) / (p1 - p0) if p1 > p0 else 1.0
            val = float(np.exp(np.log(t0) + frac * (np.log(t1) - np.log(t0))))
            return val, "interpolated"
    return None, "not_reached"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tokens", required=True)
    ap.add_argument("--n-words", type=int, default=38000)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--n-null", type=int, default=500)
    ap.add_argument("--n-power", type=int, default=200)
    ap.add_argument("--n-perm-null", type=int, default=49)
    ap.add_argument("--n-perm-power", type=int, default=19)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    lines = load_tokens_jsonl(args.tokens)
    rng = np.random.default_rng(args.seed)
    targets = [0.005, 0.01, 0.02, 0.05, 0.10, 0.20]
    results = {"config": vars(args), "targets": targets, "stats": {}}

    for kind in ("edge", "dep"):
        pf, pl, lengths, k = marginals(lines, kind)
        null = simulate_null(rng, kind, pf, pl, lengths, k, args.n_words,
                             args.n_null, args.n_perm_null)
        threshold = float(np.percentile(null, 99))
        power = simulate_power(rng, kind, pf, pl, lengths, k, args.n_words, targets,
                               args.n_power, args.n_perm_power, threshold)
        mde, how = mde_from_power(power, targets)
        results["stats"][kind] = {
            "alphabet_size": int(k),
            "null_delta_mean": float(null.mean()),
            "null_delta_sd": float(null.std(ddof=1)),
            "alpha_0.01_threshold_bits": threshold,
            "power": power,
            "mde_bits": mde,
            "mde_note": how,
        }
        print(f"[{kind}] threshold={threshold:.5f} MDE={mde} ({how})", flush=True)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
