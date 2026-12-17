#!/usr/bin/env python3
"""Experiment 3: lagged mutual information with a within-line permutation
null, and CMI_2 = I(W_i; W_{i+2} | W_{i+1}) against first-order Markov
surrogates. Writes data/exp3_results.json.
"""
import json
import sys
from collections import Counter

import numpy as np

from b8lib import load_corpus

SEED = 20261216
CORPORA = ["ZL", "IT", "LATIN", "TIMM", "NAIBBE"]
MIN_COUNT = 5
NPERM = 499
NSURR = 200
LAGS = [1, 2, 3]


def encode(lines, min_count=MIN_COUNT):
    c = Counter()
    for line in lines:
        c.update(line)
    vocab = sorted(w for w, n in c.items() if n >= min_count)
    idmap = {w: i for i, w in enumerate(vocab)}
    unk = len(idmap)
    out = [[idmap.get(w, unk) for w in line] for line in lines]
    return out, len(idmap) + 1


def flatten(lines):
    flat = np.concatenate([np.asarray(l, dtype=np.int64) for l in lines])
    lid = np.concatenate([np.full(len(l), j, dtype=np.int64) for j, l in enumerate(lines)])
    return flat, lid


def lag_indices(lines, k):
    a, b = [], []
    off = 0
    for line in lines:
        L = len(line)
        for i in range(L - k):
            a.append(off + i)
            b.append(off + i + k)
        off += L
    return np.array(a), np.array(b)


def mi(ca, cb, V):
    code = ca.astype(np.int64) * V + cb
    uniq, cnt = np.unique(code, return_counts=True)
    n = cnt.sum()
    a, b = uniq // V, uniq % V
    pa = np.bincount(a, weights=cnt, minlength=V) / n
    pb = np.bincount(b, weights=cnt, minlength=V) / n
    pab = cnt / n
    return float(np.sum(pab * np.log2(pab / (pa[a] * pb[b]))))


def cmi2(flat, ia, ib, ic, V):
    a, b, c = flat[ia], flat[ib], flat[ic]
    code = (a * V + b) * V + c
    uniq, cnt = np.unique(code, return_counts=True)
    n = cnt.sum()
    ac, bc, cc = uniq // (V * V), (uniq // V) % V, uniq % V
    p_abc = cnt / n
    p_c = np.bincount(cc, weights=cnt, minlength=V) / n
    u_ac, inv_ac, cnt_ac = np.unique(ac * V + cc, return_inverse=True, return_counts=True)
    u_bc, inv_bc, cnt_bc = np.unique(bc * V + cc, return_inverse=True, return_counts=True)
    p_ac = cnt_ac[inv_ac] / n
    p_bc = cnt_bc[inv_bc] / n
    return float(np.sum(p_abc * np.log2(p_abc * p_c[cc] / (p_ac * p_bc))))


def fit_chain(lines, V, lam):
    uc = Counter()
    bc = Counter()
    bt = Counter()
    for line in lines:
        uc.update(line)
        for i in range(1, len(line)):
            bc[(line[i - 1], line[i])] += 1
            bt[line[i - 1]] += 1
    N = sum(uc.values())
    denom = N + 0.5 * V
    pu = np.full(V, 0.5 / denom)
    for w, n in uc.items():
        pu[w] = (n + 0.5) / denom
    followers = {}
    for (ctx, w), n in bc.items():
        followers.setdefault(ctx, []).append((w, n))
    return pu, followers, bt


def make_sampler(lines, V, lam, rng):
    pu, followers, bt = fit_chain(lines, V, lam)
    cache = {}

    def cum_for(ctx):
        if ctx not in cache:
            p = (1 - lam) * pu.copy()
            tot = bt.get(ctx, 0)
            if tot:
                for w, n in followers.get(ctx, ()):
                    p[w] += lam * n / tot
            cache[ctx] = np.cumsum(p)
        return cache[ctx]

    out = []
    for line in lines:
        seq = [line[0]]
        for _ in range(1, len(line)):
            cum = cum_for(seq[-1])
            seq.append(int(np.searchsorted(cum, rng.random())))
        out.append(seq)
    return out


def load_lambda(name):
    try:
        d = json.load(open("data/exp1_results.json"))
        lams = d[name]["full"]["M1"]["lambda"]
        return float(np.mean(lams))
    except Exception:
        return 0.1


def analyze(name, lines):
    enc, V = encode(lines)
    flat, lid = flatten(enc)
    rng = np.random.RandomState(SEED)
    res = {"V": V, "n_tokens": int(len(flat)), "lags": {}}
    idx = {k: lag_indices(enc, k) for k in LAGS}
    obs = {k: mi(flat[idx[k][0]], flat[idx[k][1]], V) for k in LAGS}
    perm = {k: [] for k in LAGS}
    for _ in range(NPERM):
        fp = flat[np.lexsort((rng.random(len(flat)), lid))]
        for k in LAGS:
            a, b = idx[k]
            perm[k].append(mi(fp[a], fp[b], V))
    for k in LAGS:
        arr = np.array(perm[k])
        p = (1 + int(np.sum(arr >= obs[k]))) / (1 + NPERM)
        res["lags"][k] = {
            "I_obs": obs[k],
            "I_perm_mean": float(arr.mean()),
            "I_perm_sd": float(arr.std()),
            "delta": obs[k] - float(arr.mean()),
            "p": p,
        }
    # CMI_2 vs first-order Markov surrogates
    ta, tb, tc = [], [], []
    off = 0
    for line in enc:
        for i in range(len(line) - 2):
            ta.append(off + i)
            tb.append(off + i + 1)
            tc.append(off + i + 2)
        off += len(line)
    ta, tb, tc = np.array(ta), np.array(tb), np.array(tc)
    cmi_obs = cmi2(flat, ta, tb, tc, V)
    lam = load_lambda(name)
    srng = np.random.RandomState(SEED + 7)
    cmi_surr = []
    for _ in range(NSURR):
        sur = make_sampler(enc, V, lam, srng)
        sflat, _ = flatten(sur)
        cmi_surr.append(cmi2(sflat, ta, tb, tc, V))
    cmi_surr = np.array(cmi_surr)
    res["cmi2"] = {
        "lambda": lam,
        "cmi_obs": cmi_obs,
        "surr_mean": float(cmi_surr.mean()),
        "surr_sd": float(cmi_surr.std()),
        "surr_p99": float(np.percentile(cmi_surr, 99)),
        "p": (1 + int(np.sum(cmi_surr >= cmi_obs))) / (1 + NSURR),
    }
    return res


if __name__ == "__main__":
    names = sys.argv[1:] or CORPORA
    out = {}
    for name in names:
        lines = load_corpus(name)
        res = analyze(name, lines)
        out[name] = res
        L = res["lags"]
        print(f"{name}: " + " ".join(
            f"lag{k}: I={L[k]['I_obs']:.4f} d={L[k]['delta']:.4f} p={L[k]['p']:.3f}" for k in LAGS)
            + f" | CMI2 obs={res['cmi2']['cmi_obs']:.4f} surr={res['cmi2']['surr_mean']:.4f}"
              f"+-{res['cmi2']['surr_sd']:.4f} p={res['cmi2']['p']:.3f}", flush=True)
        with open("data/exp3_results.json", "w") as fh:
            json.dump(out, fh, indent=1)
    print("done")
