#!/usr/bin/env python3
"""G2 suffix-class transition grammar: shared library.

Voynich assault, wave 7, workstream G2. Read-only inputs; nothing outside this
folder is written. No word meaning is used anywhere.
"""
import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

WS = Path("/home/one/.openclaw/workspace")
PROJ = WS / "projects" / "voynich-assault-2026-12-16"
C4 = PROJ / "wave3" / "c4-battery" / "data"
SEED = 20261216


def prose_words(line):
    """Same cleaning as wave3/c4-battery/src/build_corpora.py."""
    s = unicodedata.normalize("NFD", line)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z]+", " ", s)
    return s.split()


def load_corpora():
    """Return id -> list of token lists (one list per line)."""
    full = json.loads((C4 / "corpora_full.json").read_text())
    corpora = {k: full[k] for k in ("ZL", "IT", "NAIBBE", "TIMM", "SHUF_V")}

    latin = []
    with open(PROJ / "wave2" / "e1-bounds" / "data" / "latin_pg218.txt",
              encoding="utf-8", errors="replace") as fh:
        for i, raw in enumerate(fh):
            if i < 5:          # Gutenberg header lines
                continue
            toks = prose_words(raw)
            if toks:
                latin.append(toks)
    corpora["LATIN"] = latin

    italian = []
    active = False
    with open(C4 / "pg45334_raw.txt", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            if "START OF THE PROJECT GUTENBERG" in raw:
                active = True
                continue
            if "END OF THE PROJECT GUTENBERG" in raw:
                break
            if active:
                toks = prose_words(raw)
                if toks:
                    italian.append(toks)
    corpora["ITALIAN"] = italian
    return corpora


def make_classes(lines, k=2, K=12):
    """Suffix class = last k characters (whole word if shorter); top K + OTHER."""
    cnt = Counter()
    for ln in lines:
        for w in ln:
            cnt[w[-k:] if len(w) >= k else w] += 1
    top = [c for c, _ in cnt.most_common(K)]
    index = {c: i for i, c in enumerate(top)}

    def cls(w):
        c = w[-k:] if len(w) >= k else w
        return index.get(c, K)

    return cls, top + ["OTHER"], cnt


def class_sequences(lines, cls):
    return [[cls(w) for w in ln] for ln in lines if ln]


def all_pairs(seqs):
    """Flat int32 arrays a, b of adjacent class ids (within lines)."""
    aa, bb = [], []
    for ln in seqs:
        if len(ln) < 2:
            continue
        arr = np.asarray(ln, dtype=np.int32)
        aa.append(arr[:-1])
        bb.append(arr[1:])
    if not aa:
        return np.zeros(0, np.int32), np.zeros(0, np.int32)
    return np.concatenate(aa), np.concatenate(bb)


def all_triples(seqs):
    """Flat arrays a, b, c for s[i-1], s[i], s[i+1] (common target set)."""
    aa, bb, cc = [], [], []
    for ln in seqs:
        if len(ln) < 3:
            continue
        arr = np.asarray(ln, dtype=np.int32)
        aa.append(arr[:-2])
        bb.append(arr[1:-1])
        cc.append(arr[2:])
    if not aa:
        return (np.zeros(0, np.int32),) * 3
    return np.concatenate(aa), np.concatenate(bb), np.concatenate(cc)


def count_matrix(a, b, K):
    M = np.zeros((K, K), dtype=np.int64)
    np.add.at(M, (a, b), 1)
    return M


def entropy(counts):
    counts = np.asarray(counts, dtype=float)
    tot = counts.sum()
    if tot <= 0:
        return 0.0
    p = counts[counts > 0] / tot
    return float(-(p * np.log2(p)).sum())


# ---------------------------------------------------------------- measures

def sparsity(M):
    K = M.shape[0]
    return float((M == 0).sum()) / (K * K)


def forbidden(M, thresh=5.0):
    """Cells with expected count > thresh under independence and observed 0."""
    K = M.shape[0]
    N = M.sum()
    rows = M.sum(axis=1).astype(float)
    cols = M.sum(axis=0).astype(float)
    F = 0
    F_exp = 0.0
    eligible = 0
    cells = []
    for i in range(K):
        for j in range(K):
            E = rows[i] * cols[j] / N
            if E > thresh:
                eligible += 1
                F_exp += math.exp(-E)
                if M[i, j] == 0:
                    F += 1
                    cells.append((int(i), int(j), float(E)))
    return {"F": F, "eligible": eligible, "F_exp": F_exp,
            "F_norm": F / eligible if eligible else float("nan"), "cells": cells}


def symmetry(M):
    K = M.shape[0]
    N = M.sum()
    P = M / N
    D_sym = 0.5 * float(np.abs(P - P.T).sum())
    rows = M.sum(axis=1).astype(float)
    D_row = 0.0
    for i in range(K):
        if rows[i] == 0:
            continue
        for j in range(K):
            if rows[j] == 0:
                continue
            D_row += 0.5 * (rows[i] / N) * abs(M[i, j] / rows[i] - M[j, i] / rows[j])
    return {"D_sym": D_sym, "D_row": float(D_row)}


def second_order_insample(a, b, c, K):
    """Entropies of the common target set: H(c), H(c|b), H(c|a,b)."""
    N = len(c)
    if N == 0:
        return {"G2": 0.0, "H_c": 0.0, "H_c_b": 0.0, "H_c_ab": 0.0}
    bc = np.bincount(b * K + c, minlength=K * K).astype(float)
    bcnt = np.bincount(b, minlength=K).astype(float)
    abc = np.bincount((a * K + b) * K + c, minlength=K ** 3).astype(float)
    abcnt = np.bincount(a * K + b, minlength=K * K).astype(float)
    H_c = entropy(np.bincount(c, minlength=K))
    H_bc = entropy(bc)
    H_b = entropy(bcnt)
    H_abc = entropy(abc)
    H_ab = entropy(abcnt)
    H_c_b = H_bc - H_b
    H_c_ab = H_abc - H_ab
    return {"G2": float(H_c_b - H_c_ab), "H_c": H_c,
            "H_c_b": float(H_c_b), "H_c_ab": float(H_c_ab)}


# ---------------------------------------------------------------- CV gain

ALPHAS = (0.01, 0.1, 0.5, 1.0, 2.0)


def _counts(seqs, K):
    a, b, c = all_triples(seqs)
    c1 = np.zeros((K, K), dtype=np.float64)          # context b -> target c
    c2 = np.zeros((K * K, K), dtype=np.float64)      # context (a,b) -> target c
    np.add.at(c1, (b, c), 1)
    np.add.at(c2, (a * K + b, c), 1)
    return c1, c2, len(c)


def _logloss(tab, ctx, tgt, alpha):
    """Mean -log2 p over targets; tab rows are contexts."""
    rowsum = tab.sum(axis=1)
    p = (tab[ctx, tgt] + alpha) / (rowsum[ctx] + alpha * tab.shape[1])
    return float(-np.log2(p).mean())


def cv_gain(seqs, K, folds=5, rng_seed=SEED, alphas=ALPHAS):
    """5-fold CV: held-out log-loss difference first-order minus second-order."""
    rng = np.random.default_rng(rng_seed)
    order = rng.permutation(len(seqs))
    fold = np.empty(len(seqs), dtype=int)
    for f in range(folds):
        fold[order[f::folds]] = f
    per_fold = []
    for f in range(folds):
        train = [seqs[i] for i in range(len(seqs)) if fold[i] != f]
        test = [seqs[i] for i in range(len(seqs)) if fold[i] == f]
        # inner split for alpha selection
        inner = np.random.default_rng(rng_seed + 1 + f)
        perm = inner.permutation(len(train))
        nval = max(1, int(0.2 * len(train)))
        val = [train[i] for i in perm[:nval]]
        sub = [train[i] for i in perm[nval:]]
        c1s, c2s, _ = _counts(sub, K)
        c1v, c2v, nv = _counts(val, K)
        if nv == 0:
            continue
        av, bv, cv = all_triples(val)
        best = {}
        for name, tab, ctx in (("m1", c1s, bv), ("m2", c2s, av * K + bv)):
            scores = [( _logloss(tab, ctx, cv, al), al) for al in alphas]
            best[name] = min(scores)[1]
        c1t, c2t, nt = _counts(train, K)
        at, bt, ct = all_triples(test)
        if nt == 0 or len(ct) == 0:
            continue
        ll1 = _logloss(c1t, bt, ct, best["m1"])
        ll2 = _logloss(c2t, at * K + bt, ct, best["m2"])
        per_fold.append({"fold": f, "n": int(len(ct)),
                         "alpha1": best["m1"], "alpha2": best["m2"],
                         "ll1": ll1, "ll2": ll2, "G2_cv": ll1 - ll2})
    if not per_fold:
        return {"G2_cv": float("nan"), "se": float("nan"), "folds": []}
    g = np.array([x["G2_cv"] for x in per_fold])
    return {"G2_cv": float(g.mean()),
            "se": float(g.std(ddof=1) / math.sqrt(len(g))) if len(g) > 1 else float("nan"),
            "folds": per_fold}


# ---------------------------------------------------------------- surrogates

def shuffle_within_lines(seqs, rng):
    return [list(rng.permutation(ln)) for ln in seqs]


def first_order_surrogate(seqs, K, rng):
    """Sample class sequences from the observed first-order matrix, same lengths."""
    a, b = all_pairs(seqs)
    M = count_matrix(a, b, K).astype(float)
    P = (M + 0.5) / (M.sum(axis=1, keepdims=True) + 0.5 * K)
    init = np.bincount([ln[0] for ln in seqs if ln], minlength=K).astype(float)
    init = init / init.sum()
    out = []
    for ln in seqs:
        n = len(ln)
        s = [int(rng.choice(K, p=init))]
        for _ in range(n - 1):
            s.append(int(rng.choice(K, p=P[s[-1]])))
        out.append(s)
    return out


def second_order_copy_surrogate(seqs, K, rng, p_copy=0.5):
    """Positive control: with prob p_copy next = class two positions back,
    else draw from the observed first-order row."""
    a, b = all_pairs(seqs)
    M = count_matrix(a, b, K).astype(float)
    P = (M + 0.5) / (M.sum(axis=1, keepdims=True) + 0.5 * K)
    init = np.bincount([ln[0] for ln in seqs if ln], minlength=K).astype(float)
    init = init / init.sum()
    out = []
    for ln in seqs:
        n = len(ln)
        s = [int(rng.choice(K, p=init))]
        if n > 1:
            s.append(int(rng.choice(K, p=P[s[-1]])))
        for i in range(2, n):
            if rng.random() < p_copy:
                s.append(s[i - 2])
            else:
                s.append(int(rng.choice(K, p=P[s[-1]])))
        out.append(s)
    return out


# ---------------------------------------------------------------- sampling

def subsample_pairs(a, b, N, rng):
    """Uniform random subset of N adjacent pairs."""
    if len(a) <= N:
        idx = np.arange(len(a))
    else:
        idx = rng.choice(len(a), size=N, replace=False)
    return a[idx], b[idx]


def subsample_triples(tri, N, rng):
    a, b, c = tri
    if len(a) <= N:
        idx = np.arange(len(a))
    else:
        idx = rng.choice(len(a), size=N, replace=False)
    return a[idx], b[idx], c[idx]


def quantile(vals, q):
    return float(np.quantile(np.asarray(vals, dtype=float), q))
