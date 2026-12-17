#!/usr/bin/env python3
"""Q36 shared library: corpora, bag canonicalisation, order statistics, G.

Adapted (read-only reuse, same project) from:
  - wave5/b8-neighbors/src/exp1.py and b8lib.py  (Markov-gain pipeline G)
  - wave5/c7-ciphers/src/metrics.py               (h2, position NMI)
No file outside wave18/q36/ is written.
"""
import json
import math
import os
import re
from collections import Counter

import numpy as np

PROJ = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16"
Q36 = os.path.join(PROJ, "wave18", "q36")
DATA = os.path.join(Q36, "data")

TOK = re.compile(r"^[a-z]+$")
EVA_MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")
HEB = re.compile(r"^[\u05d0-\u05ea]+$")


# ---------------------------------------------------------------- corpora

def split_glyphs(tok):
    out, i = [], 0
    while i < len(tok):
        for g in EVA_MULTI:
            if tok.startswith(g, i):
                out.append(g)
                i += len(g)
                break
        else:
            out.append(tok[i])
            i += 1
    return out


def units(word, kind):
    if kind == "eva":
        return split_glyphs(word)
    if kind == "gc":
        return list(word)
    return list(word)


def _jsonl_lines(path):
    lines = []
    with open(path) as f:
        for line in f:
            rec = json.loads(line)
            toks = [t.lower() for t in rec["tokens"] if TOK.match(t.lower())]
            if toks:
                lines.append(toks)
    return lines


def _text_lines(path):
    lines = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            toks = [t.lower() for t in line.split() if TOK.match(t.lower())]
            if toks:
                lines.append(toks)
    return lines


def _hebrew_lines(path):
    lines = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            toks = [t for t in line.split() if HEB.match(t)]
            if toks:
                lines.append(toks)
    return lines


def load_corpora():
    """name -> (lines, kind). Read-only sources only."""
    c = {}
    c["ZL"] = (_jsonl_lines(f"{PROJ}/wave1/b1-corpus/data/tokens_zl.jsonl"), "eva")
    c["IT"] = (_jsonl_lines(f"{PROJ}/wave1/b1-corpus/data/tokens_it.jsonl"), "eva")
    c["GC"] = (_jsonl_lines(f"{PROJ}/wave1/b1-corpus/data/tokens_gc.jsonl"), "gc")
    c["LATIN"] = (_text_lines(f"{PROJ}/wave2/e1-bounds/data/latin_pg218.txt"), "lat")
    ital = []
    with open(f"{PROJ}/wave3/c4-battery/data/pg45334_raw.txt", encoding="utf-8", errors="replace") as f:
        for line in f:
            toks = [t.lower() for t in line.split() if TOK.match(t.lower())]
            if toks:
                ital.append(toks)
    c["ITALIAN"] = (ital, "lat")
    c["HEBREW"] = (_hebrew_lines(f"{DATA}/hebrew_genesis_lines.txt"), "heb")
    return c


def truncate(lines, n):
    out, tot = [], 0
    for ln in lines:
        if tot + len(ln) > n:
            keep = n - tot
            if keep > 0:
                out.append(ln[:keep])
            break
        out.append(ln)
        tot += len(ln)
    return out


def to_units(lines, kind):
    """Lines of words -> lines of tuples of glyph units."""
    return [[tuple(units(w, kind)) for w in ln] for ln in lines]


def bag_strings(unit_lines):
    """Bag words as '|'-joined sorted units (hashable, unambiguous)."""
    return [["|".join(sorted(us)) for us in ln] for ln in unit_lines]


# ---------------------------------------------------------------- metrics

def entropy(counts):
    counts = np.asarray(counts, dtype=float)
    tot = counts.sum()
    if tot <= 0:
        return 0.0
    p = counts[counts > 0] / tot
    return float(-(p * np.log2(p)).sum())


def h2_stat(unit_lines):
    """H(g_{i+1} | g_i) over within-word unit pairs, plug-in bits (C7 F1)."""
    bi, prev = Counter(), Counter()
    for ln in unit_lines:
        for us in ln:
            for x, y in zip(us, us[1:]):
                bi[(x, y)] += 1
                prev[x] += 1
    return entropy(list(bi.values())) - entropy(list(prev.values()))


def _nmi(a, b, ncat_b):
    a = np.asarray(a); b = np.asarray(b)
    ka = int(a.max()) + 1
    joint = np.zeros((ka, ncat_b))
    np.add.at(joint, (a, b), 1)
    n = joint.sum()
    pa, pb, pj = joint.sum(1) / n, joint.sum(0) / n, joint / n
    nz = pj > 0
    mi = float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())
    hs, hp = entropy(joint.sum(1)), entropy(joint.sum(0))
    return mi / math.sqrt(hs * hp) if hs and hp else float("nan")


POSITIONS = ("first", "second", "middle", "penult", "last")


def f7b_stat(unit_lines):
    """Position NMI with class = last glyph (C7 F7b)."""
    S, P = [], []
    for ln in unit_lines:
        n = len(ln)
        if n < 5:
            continue
        for i, us in enumerate(ln):
            if not us:
                continue
            pos = ("first" if i == 0 else "second" if i == 1 else
                   "last" if i == n - 1 else "penult" if i == n - 2 else "middle")
            S.append(us[-1]); P.append(pos)
    if not S:
        return float("nan")
    cats = sorted(set(S))
    ci = {c: i for i, c in enumerate(cats)}
    pi = {p: i for i, p in enumerate(POSITIONS)}
    return _nmi([ci[x] for x in S], [pi[x] for x in P], len(POSITIONS))


def f4_raw(unit_lines):
    """Raw within-line boundary MI I(last unit of w_i; first unit of w_{i+1})."""
    a, b = [], []
    for ln in unit_lines:
        for w1, w2 in zip(ln, ln[1:]):
            if w1 and w2:
                a.append(w1[-1]); b.append(w2[0])
    if not a:
        return float("nan")
    cats = sorted(set(a) | set(b))
    ci = {c: i for i, c in enumerate(cats)}
    A = np.array([ci[x] for x in a]); B = np.array([ci[x] for x in b])
    k = len(cats)
    joint = np.zeros((k, k))
    np.add.at(joint, (A, B), 1)
    n = joint.sum()
    pa, pb, pj = joint.sum(1) / n, joint.sum(0) / n, joint / n
    nz = pj > 0
    return float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())


def word_mi_raw(lines):
    """Raw lag-1 word MI inside lines (string tokens)."""
    a, b = [], []
    for ln in lines:
        for w1, w2 in zip(ln, ln[1:]):
            a.append(w1); b.append(w2)
    cats = sorted(set(a) | set(b))
    ci = {c: i for i, c in enumerate(cats)}
    A = np.array([ci[x] for x in a]); B = np.array([ci[x] for x in b])
    k = len(cats)
    joint = np.zeros((k, k))
    np.add.at(joint, (A, B), 1)
    n = joint.sum()
    pa, pb, pj = joint.sum(1) / n, joint.sum(0) / n, joint / n
    nz = pj > 0
    return float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())


# ---------------------------------------------------------------- G pipeline

SEED = 20261216
NFOLD = 5
LAMBDAS = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99]


def make_folds(n, seed=SEED):
    idx = np.random.RandomState(seed).permutation(n)
    fold = np.empty(n, dtype=int)
    fold[idx] = np.arange(n) % NFOLD
    return fold


def _build_vocab(train):
    c = Counter()
    for ln in train:
        c.update(ln)
    return {w for w, k in c.items() if k >= 2}


def _map(lines, vocab):
    return [[w if w in vocab else "UNK" for w in ln] for ln in lines]


def _counts_unigram(lines):
    c = Counter()
    for ln in lines:
        c.update(ln)
    return c


def _uni_dist(c, V):
    N = sum(c.values())
    den = N + 0.5 * V
    return {w: (k + 0.5) / den for w, k in c.items()}, 0.5 / den


def _counts_bigram(lines):
    c = Counter()
    for ln in lines:
        for i in range(1, len(ln)):
            c[(ln[i - 1], ln[i])] += 1
    return c


def _ctx_totals(c):
    t = Counter()
    for (x, _), k in c.items():
        t[x] += k
    return t


def _logloss_uni(lines, ud, floor):
    tot, n = 0.0, 0
    for ln in lines:
        for i in range(1, len(ln)):
            tot -= math.log2(ud.get(ln[i], floor)); n += 1
    return tot, n


def _logloss_interp(lines, bc, bt, ud, floor, lam):
    tot, n = 0.0, 0
    for ln in lines:
        for i in range(1, len(ln)):
            ctx, w = ln[i - 1], ln[i]
            pml = bc.get((ctx, w), 0) / bt[ctx] if bt.get(ctx) else 0.0
            p = lam * pml + (1 - lam) * ud.get(w, floor)
            tot -= math.log2(p); n += 1
    return tot, n


def _best_lambda(inner, bc, bt, ud, floor):
    best, best_ll = None, None
    for lam in LAMBDAS:
        ll, _ = _logloss_interp(inner, bc, bt, ud, floor, lam)
        if best_ll is None or ll < best_ll:
            best, best_ll = lam, ll
    return best


def run_g(lines, seed=SEED):
    """5-fold CV Markov gain G = M0 - M1 (b8 exp1 core, M0/M1 only)."""
    fold = make_folds(len(lines), seed)
    m0b = m0n = m1b = m1n = 0.0
    per_fold = []
    for f in range(NFOLD):
        train = [lines[i] for i in range(len(lines)) if fold[i] != f]
        test = [lines[i] for i in range(len(lines)) if fold[i] == f]
        vocab = _build_vocab(train)
        tr, te = _map(train, vocab), _map(test, vocab)
        V = len(vocab) + 1
        ud, floor = _uni_dist(_counts_unigram(tr), V)
        ridx = np.random.RandomState(SEED + 1).permutation(len(tr))
        nval = max(1, int(0.2 * len(tr)))
        val = [tr[i] for i in ridx[:nval]]
        itr = [tr[i] for i in ridx[nval:]]
        ll0, n0 = _logloss_uni(te, ud, floor)
        bc_v = _counts_bigram(itr); bt_v = _ctx_totals(bc_v)
        lam = _best_lambda(val, bc_v, bt_v, ud, floor)
        bc = _counts_bigram(tr); bt = _ctx_totals(bc)
        ll1, n1 = _logloss_interp(te, bc, bt, ud, floor, lam)
        m0b += ll0; m0n += n0; m1b += ll1; m1n += n1
        per_fold.append(ll0 / n0 - ll1 / n1)
    g = m0b / m0n - m1b / m1n
    return {"M0": m0b / m0n, "M1": m1b / m1n, "G": g,
            "fold_G_mean": float(np.mean(per_fold)),
            "fold_G_se": float(np.std(per_fold, ddof=1) / math.sqrt(NFOLD)),
            "per_fold": [float(x) for x in per_fold]}


def shuffle_units(unit_lines, rng):
    out = []
    for ln in unit_lines:
        new = []
        for us in ln:
            u = list(us)
            rng.shuffle(u)
            new.append(tuple(u))
        out.append(new)
    return out
