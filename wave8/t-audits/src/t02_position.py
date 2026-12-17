#!/usr/bin/env python3
"""T02 - conditioning S_dep on position (DECISIVE_TESTS.md section 5).

For adjacent word pairs on lines n >= 5: C = (position class of w_i,
position class of w_{i+1}). Statistic 1: CMI = I(A;B|C) with a matched
within-cell permutation null; share = Delta_CMI / Delta_dep. Statistic 2:
held-out predictive gain of P(B|C,A) over P(B|C), 5-fold CV by lines.

Corpora: ZL, IT (primary); LATIN and SYN-POS (controls; SYN-POS is
position-mediated by construction and must give share <= 0.20).

Writes ../data/t02_position.json. Read-only on all inputs.
"""
import json
import math
import os

import numpy as np

import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "t02_position.json")
NPERM = 999
ALPHA = 10.0
NFOLD = 5


def pair_table(lines):
    """A, B, C (cell id) for adjacent pairs on lines n >= 5."""
    pos_idx = {p: i for i, p in enumerate(C.POSITIONS)}
    A, B, Cc = [], [], []
    for line in lines:
        pos = C.position_of(len(line))
        for i in range(len(line) - 1):
            A.append(line[i][-1])
            B.append(line[i + 1][0])
            Cc.append(pos_idx[pos[i]] * 5 + pos_idx[pos[i + 1]])
    return A, B, np.asarray(Cc)


def cmi_with_null(lines, nperm=NPERM, seed=C.SEED):
    A, B, Cc = pair_table(lines)
    x, kx = C.encode(A)
    y, ky = C.encode(B)
    k = max(kx, ky)
    cells = C.encode(Cc)[0]
    ncell = cells.max() + 1
    # observed CMI
    def cmi(xx, yy):
        tot = 0.0
        n = len(xx)
        for c in range(ncell):
            m = cells == c
            if m.sum():
                tot += (m.sum() / n) * C.mi_codes(xx[m], yy[m], k, k)
        return tot
    obs = cmi(x, y)
    rng = np.random.default_rng(seed)
    null = np.empty(nperm)
    for i in range(nperm):
        yp = C.permute_within_groups(rng, cells, y)
        null[i] = cmi(x, yp)
    dep = C.sdep(lines, nperm=199, seed=seed)
    delta = obs - null.mean()
    return {"n_pairs": int(len(x)), "cells": int(ncell),
            "cmi": float(obs), "cell_null_mean": float(null.mean()),
            "delta_cmi": float(delta), "delta_dep": dep["delta"],
            "share": float(delta / dep["delta"]) if dep["delta"] else float("nan"),
            "p": float((1 + np.sum(null >= obs)) / (nperm + 1))}


def predictive_gain(lines, nfold=NFOLD, alpha=ALPHA, seed=C.SEED):
    """Held-out logloss gain of P(B|C,A) over P(B|C), bits per pair."""
    A, B, Cc = pair_table(lines)
    words = {}
    for v in B:
        words.setdefault(v, len(words))
    # fold by line: reassign line ids
    lines_idx = []
    for li, line in enumerate(lines):
        for _ in range(len(line) - 1):
            lines_idx.append(li)
    lines_idx = np.asarray(lines_idx)
    rng = np.random.RandomState(seed)
    order = rng.permutation(len(lines))
    fold_line = np.empty(len(lines), dtype=int)
    fold_line[order] = np.arange(len(lines)) % nfold
    fold = fold_line[lines_idx]
    A_c, _ = C.encode(A)
    B_c, _ = C.encode(B)
    C_c, _ = C.encode(Cc)
    nB = B_c.max() + 1
    nA = A_c.max() + 1
    nC = C_c.max() + 1
    tot0, tot1, n = 0.0, 0.0, 0
    for f in range(nfold):
        tr = fold != f
        te = fold == f
        # margins
        pb = np.bincount(B_c[tr], minlength=nB) + 0.5
        pb = pb / pb.sum()
        nCB = np.zeros((nC, nB))
        np.add.at(nCB, (C_c[tr], B_c[tr]), 1)
        nC_ = nCB.sum(axis=1)
        pc = (nCB + alpha * pb[None, :]) / (nC_[:, None] + alpha)
        nCAB = np.zeros((nC, nA, nB))
        np.add.at(nCAB, (C_c[tr], A_c[tr], B_c[tr]), 1)
        nCA = nCAB.sum(axis=2)
        for c, a, b in zip(C_c[te], A_c[te], B_c[te]):
            p0 = pc[c, b]
            base = pc[c]
            p1 = (nCAB[c, a, b] + alpha * base[b]) / (nCA[c, a] + alpha)
            tot0 -= math.log2(p0)
            tot1 -= math.log2(p1)
            n += 1
    return {"gain_bits_per_pair": (tot0 - tot1) / n, "n_test": int(n)}


def syn_pos(lines, seed=C.SEED):
    """Words drawn i.i.d. from the empirical P(W|position): position-mediated."""
    rng = np.random.default_rng(seed)
    dist = {p: {} for p in C.POSITIONS}
    tot = {p: 0 for p in C.POSITIONS}
    for line in lines:
        pos = C.position_of(len(line))
        for w, p in zip(line, pos):
            key = "".join(w)
            dist[p][key] = dist[p].get(key, 0) + 1
            tot[p] += 1
    tables = {}
    for p in C.POSITIONS:
        keys = list(dist[p])
        probs = np.array([dist[p][k] for k in keys], dtype=float)
        tables[p] = (keys, probs / probs.sum())
    out = []
    for line in lines:
        pos = C.position_of(len(line))
        words = []
        for p in pos:
            keys, probs = tables[p]
            words.append(C.eva_greedy(keys[rng.choice(len(keys), p=probs)]))
        out.append(words)
    return out


def latin_lines():
    path = os.path.join(HERE, "..", "data", "latin_pg218.txt")
    lines = []
    for raw in open(path, encoding="utf-8"):
        toks = []
        for t in raw.lower().split():
            t = "".join(ch for ch in t if "a" <= ch <= "z")
            if t:
                u = C.eva_greedy(t)
                if C.valid_units(u, C.eva_allowed()):
                    toks.append(u)
        if toks:
            lines.append(toks)
    return lines


def main():
    out = {}
    zl = C.token_lines(C.load_tokens("ZL"), C.eva_greedy, C.eva_allowed(), True, 5)
    it = C.token_lines(C.load_tokens("IT"), C.eva_greedy, C.eva_allowed(), True, 5)
    lat = [l for l in latin_lines() if len(l) >= 5]
    corpora = {"ZL": zl, "IT": it, "LATIN": lat, "SYN_POS": syn_pos(zl)}
    for name, lines in corpora.items():
        r = cmi_with_null(lines)
        r.update(predictive_gain(lines))
        out[name] = r
        print(name, {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()},
              flush=True)
    # decision rules
    decisions = {}
    for name in corpora:
        r = out[name]
        if r["delta_cmi"] <= 0.02 and r["share"] <= 0.20:
            pos = "POSITION-MEDIATED"
        elif r["share"] <= 0.50:
            pos = "PARTIALLY"
        else:
            pos = "NOT"
        model = "material" if r["gain_bits_per_pair"] >= 0.01 else (
            "negligible" if r["gain_bits_per_pair"] <= 0.005 else "weak")
        decisions[name] = {"position_verdict": pos, "model_gain": model}
    out["_decision"] = decisions
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)
    print("DECISION", decisions)


if __name__ == "__main__":
    main()
