#!/usr/bin/env python3
"""Experiment 1: 5-fold CV perplexity of word-bigram Markov vs suffix-class
bigram vs shuffled baseline (and order-2 for Experiment 3's primary test).

Writes data/exp1_results.json and data/exp1_folds.csv.
"""
import csv
import json
import math
import os
import sys
from collections import Counter

import numpy as np

from b8lib import load_corpus, suffix_class

SEED = 20261216
NFOLD = 5
LAMBDAS = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99]
CORPORA = ["ZL", "IT", "LATIN", "TIMM", "NAIBBE"]


def make_folds(n, seed=SEED):
    idx = np.random.RandomState(seed).permutation(n)
    fold = np.empty(n, dtype=int)
    fold[idx] = np.arange(n) % NFOLD
    return fold


def build_vocab(train_lines):
    c = Counter()
    for line in train_lines:
        c.update(line)
    return {w for w, n in c.items() if n >= 2}


def map_lines(lines, vocab):
    return [[w if w in vocab else "UNK" for w in line] for line in lines]


def counts_unigram(lines):
    c = Counter()
    for line in lines:
        c.update(line)
    return c


def uni_dist(c, V):
    N = sum(c.values())
    denom = N + 0.5 * V
    d = {w: (n + 0.5) / denom for w, n in c.items()}
    floor = 0.5 / denom
    return d, floor


def counts_bigram(lines, ctx_fn):
    c = Counter()
    for line in lines:
        for i in range(1, len(line)):
            c[(ctx_fn(line[i - 1]), line[i])] += 1
    return c


def ctx_totals(c):
    tot = Counter()
    for (ctx, w), n in c.items():
        tot[ctx] += n
    return tot


def counts_trigram(lines):
    c = Counter()
    for line in lines:
        for i in range(2, len(line)):
            c[(line[i - 2], line[i - 1], line[i])] += 1
    return c


def logloss_uni(lines, ud, floor, min_pos=1):
    tot = 0.0
    n = 0
    for line in lines:
        for i in range(min_pos, len(line)):
            w = line[i]
            p = ud.get(w, floor)
            tot -= math.log2(p)
            n += 1
    return tot, n


def logloss_interp(lines, bc, bt, ud, floor, lam, min_pos=1, ctx_fn=None):
    if ctx_fn is None:
        ctx_fn = lambda w: w
    tot = 0.0
    n = 0
    for line in lines:
        for i in range(min_pos, len(line)):
            ctx = ctx_fn(line[i - 1])
            w = line[i]
            pml = bc.get((ctx, w), 0) / bt[ctx] if bt.get(ctx) else 0.0
            p = lam * pml + (1 - lam) * ud.get(w, floor)
            tot -= math.log2(p)
            n += 1
    return tot, n


def logloss_order2(lines, tc, t3tot, bc, bt, ud, floor, l1, l2):
    tot = 0.0
    n = 0
    for line in lines:
        for i in range(2, len(line)):
            w0, w1, w = line[i - 2], line[i - 1], line[i]
            p2 = bc.get((w1, w), 0) / bt[w1] if bt.get(w1) else 0.0
            base = l1 * p2 + (1 - l1) * ud.get(w, floor)
            t3 = t3tot.get((w0, w1), 0)
            if t3:
                p3 = tc.get((w0, w1, w), 0) / t3
                p = l2 * p3 + (1 - l2) * base
            else:
                p = base
            tot -= math.log2(p)
            n += 1
    return tot, n


def best_lambda(inner_lines, bc, bt, ud, floor, min_pos, ctx_fn=None):
    best, best_ll = None, None
    for lam in LAMBDAS:
        ll, n = logloss_interp(inner_lines, bc, bt, ud, floor, lam, min_pos, ctx_fn)
        if best_ll is None or ll < best_ll:
            best, best_ll = lam, ll
    return best


def run_corpus(name, lines, shuffle=False, rng_seed=SEED):
    if shuffle:
        rng = np.random.RandomState(rng_seed)
        lines = [list(rng.permutation(line)) for line in lines]
    fold = make_folds(len(lines))
    out = {k: {"bits": 0.0, "n": 0, "per_fold": []} for k in ["M0", "M1", "M2", "M4", "M1p2", "M0p2"]}
    for f in range(NFOLD):
        train = [lines[i] for i in range(len(lines)) if fold[i] != f]
        test = [lines[i] for i in range(len(lines)) if fold[i] == f]
        vocab = build_vocab(train)
        tr = map_lines(train, vocab)
        te = map_lines(test, vocab)
        V = len(vocab) + 1
        uc = counts_unigram(tr)
        ud, floor = uni_dist(uc, V)
        # inner validation split (20% of training lines)
        ridx = np.random.RandomState(SEED + 1).permutation(len(tr))
        nval = max(1, int(0.2 * len(tr)))
        val = [tr[i] for i in ridx[:nval]]
        itr = [tr[i] for i in ridx[nval:]]
        # M0
        ll0, n0 = logloss_uni(te, ud, floor, 1)
        out["M0"]["bits"] += ll0
        out["M0"]["n"] += n0
        out["M0"]["per_fold"].append(ll0 / n0)
        # M1
        bc = counts_bigram(itr, lambda w: w)
        bt = ctx_totals(bc)
        lam = best_lambda(val, bc, bt, ud, floor, 1)
        bc = counts_bigram(tr, lambda w: w)
        bt = ctx_totals(bc)
        ll1, n1 = logloss_interp(te, bc, bt, ud, floor, lam, 1)
        out["M1"]["bits"] += ll1
        out["M1"]["n"] += n1
        out["M1"]["per_fold"].append(ll1 / n1)
        out["M1"]["lambda"] = out["M1"].get("lambda", []) + [lam]
        # same M1 and M0 evaluated on the order-2 target set (positions >= 2)
        ll1b, n1b = logloss_interp(te, bc, bt, ud, floor, lam, 2)
        out["M1p2"]["bits"] += ll1b
        out["M1p2"]["n"] += n1b
        out["M1p2"]["per_fold"].append(ll1b / n1b)
        ll0b, n0b = logloss_uni(te, ud, floor, 2)
        out["M0p2"]["bits"] += ll0b
        out["M0p2"]["n"] += n0b
        out["M0p2"]["per_fold"].append(ll0b / n0b)
        # M2
        bc2 = counts_bigram(itr, suffix_class)
        bt2 = ctx_totals(bc2)
        lam2 = best_lambda(val, bc2, bt2, ud, floor, 1, suffix_class)
        bc2 = counts_bigram(tr, suffix_class)
        bt2 = ctx_totals(bc2)
        ll2, n2 = logloss_interp(te, bc2, bt2, ud, floor, lam2, 1, suffix_class)
        out["M2"]["bits"] += ll2
        out["M2"]["n"] += n2
        out["M2"]["per_fold"].append(ll2 / n2)
        out["M2"]["lambda"] = out["M2"].get("lambda", []) + [lam2]
        # M4 (order-2): tune (l1, l2) jointly on validation, min_pos=2
        tc_v = counts_trigram(itr)
        t3tot_v = Counter()
        for (a, b, w), n in tc_v.items():
            t3tot_v[(a, b)] += n
        bcv = counts_bigram(itr, lambda w: w)
        btv = ctx_totals(bcv)
        best = (None, None, None)
        constrained = os.environ.get("B8_UNCONSTRAINED", "") != "1"
        for l1 in [x for x in LAMBDAS if x > 0]:
            for l2 in [x for x in LAMBDAS if (x <= l1 or not constrained)]:
                ll, n = logloss_order2(val, tc_v, t3tot_v, bcv, btv, ud, floor, l1, l2)
                if best[2] is None or ll < best[2]:
                    best = (l1, l2, ll)
        l1, l2 = best[0], best[1]
        tc = counts_trigram(tr)
        t3tot = Counter()
        for (a, b, w), n in tc.items():
            t3tot[(a, b)] += n
        bc = counts_bigram(tr, lambda w: w)
        bt = ctx_totals(bc)
        ll4, n4 = logloss_order2(te, tc, t3tot, bc, bt, ud, floor, l1, l2)
        out["M4"]["bits"] += ll4
        out["M4"]["n"] += n4
        out["M4"]["per_fold"].append(ll4 / n4)
        out["M4"]["lambda"] = out["M4"].get("lambda", []) + [(l1, l2)]
        print(f"  {name}{' shuffled' if shuffle else ''} fold {f}: lam1={lam} lam2={lam2} lam4={l1},{l2}", flush=True)
    for k in out:
        out[k]["bits"] /= out[k]["n"]
    return out


def synth_order2(seed=SEED):
    """Validation control: pure order-2 process (w_i = w_{i-2} with p=0.3,
    else a unigram draw), ZL line lengths. Should show M1 gain ~ 0 and a
    real M4 gain."""
    zl = load_corpus("ZL")
    rng = np.random.RandomState(seed)
    pool = [w for line in zl for w in line]
    lines = []
    for line in zl:
        out = []
        for i in range(len(line)):
            if i >= 2 and rng.rand() < 0.3:
                out.append(out[i - 2])
            else:
                out.append(pool[rng.randint(len(pool))])
        lines.append(out)
    return lines


if __name__ == "__main__":
    names = sys.argv[1:] or CORPORA
    results = {}
    for name in names:
        lines = synth_order2() if name == "SYN2" else load_corpus(name)
        print(f"{name}: {sum(len(l) for l in lines)} tokens, {len(lines)} lines", flush=True)
        res = {"n_tokens": sum(len(l) for l in lines), "n_lines": len(lines)}
        res["full"] = run_corpus(name, lines, shuffle=False)
        res["shuffled"] = run_corpus(name, lines, shuffle=True)
        results[name] = res
        print(f"{name}: M0={res['full']['M0']['bits']:.3f} M1={res['full']['M1']['bits']:.3f} "
              f"M2={res['full']['M2']['bits']:.3f} M4={res['full']['M4']['bits']:.3f} "
              f"| shuf M0={res['shuffled']['M0']['bits']:.3f} M1={res['shuffled']['M1']['bits']:.3f}", flush=True)
        with open(os.environ.get("B8_OUT", "data/exp1_results.json"), "w") as fh:
            json.dump(results, fh, indent=1)
    print("done")
