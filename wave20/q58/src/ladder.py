#!/usr/bin/env python3
"""Q58 Experiment B: the Markov ladder.

Message-free n-gram generators fitted on ZL, each reproduced in turn:
  B0 unigram letters -> h1
  B1 bigram letters  -> h2
  B2 unigram words   -> negative control for F4
  B3 bigram words    -> F4 (and F7 as a pre-registered negative)
Five replicates per generator, seed 20261217 + r, generated on ZL's own
line and word-length structure. Writes data/ladder_results.json.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import metrics

BASE = HERE.parent
DATA = BASE / "data"
WS = Path("/home/one/.openclaw/workspace")
SHARED = WS / "tmp" / "voynich-2026-12-16"
SEED = 20261217
REPS = 5
NPERM = 199


def sample_dist(rng, items, probs):
    r = rng.random()
    c = 0.0
    for it, p in zip(items, probs):
        c += p
        if r <= c:
            return it
    return items[-1]


def build_letter_models(lines):
    uni = Counter()
    bi = defaultdict(Counter)
    for ln in lines:
        for w in ln:
            gs = metrics.split_glyphs(w)
            for g in gs:
                uni[g] += 1
            for x, y in zip(gs, gs[1:]):
                bi[x][y] += 1
    uni_items = list(uni)
    uni_p = np.array([uni[g] for g in uni_items], dtype=float)
    uni_p /= uni_p.sum()
    bi_items, bi_p = {}, {}
    for x, c in bi.items():
        tot = sum(c.values())
        bi_items[x] = list(c)
        bi_p[x] = np.array([c[y] / tot for y in c])
    return (uni_items, uni_p), (bi_items, bi_p)


def build_word_models(lines):
    wc = Counter(w for ln in lines for w in ln)
    items = list(wc)
    p = np.array([wc[w] for w in items], dtype=float)
    p /= p.sum()
    trans = defaultdict(Counter)
    for ln in lines:
        for a, b in zip(ln, ln[1:]):
            trans[a][b] += 1
    t_items, t_p = {}, {}
    for a, c in trans.items():
        tot = sum(c.values())
        t_items[a] = list(c)
        t_p[a] = np.array([c[b] / tot for b in c])
    return (items, p), (t_items, t_p)


def gen_letters(lines, uni, bi, order, rng):
    out = []
    ui, up = uni
    for ln in lines:
        nl = []
        for w in ln:
            L = len(metrics.split_glyphs(w))
            gs = []
            for i in range(L):
                if order == 0 or i == 0:
                    g = sample_dist(rng, ui, up)
                else:
                    prev = gs[-1]
                    if prev in bi[0] and len(bi[0][prev]):
                        g = sample_dist(rng, bi[0][prev], bi[1][prev])
                    else:
                        g = sample_dist(rng, ui, up)
                gs.append(g)
            nl.append("".join(gs))
        out.append(nl)
    return out


def gen_words(lines, uni, bi, order, rng):
    out = []
    ui, up = uni
    for ln in lines:
        nl = []
        prev = None
        for _ in range(len(ln)):
            if order == 0 or prev is None or prev not in bi[0]:
                w = sample_dist(rng, ui, up)
            else:
                w = sample_dist(rng, bi[0][prev], bi[1][prev])
            nl.append(w)
            prev = w
        out.append(nl)
    return out


def f4_of(lines, rng):
    glyphs_of = metrics.split_glyphs
    a, b, lid = metrics.boundary_pairs(lines, glyphs_of)
    a, _ = metrics.encode(a)
    b, _ = metrics.encode(b)
    k = max(a.max() + 1, b.max() + 1)
    obs = metrics.mi_pairs(a, b, k)
    null = np.empty(NPERM)
    for i in range(NPERM):
        null[i] = metrics.mi_pairs(a, metrics.within_group_shuffle(b, lid, rng), k)
    return float(obs - null.mean())


def main():
    lines = metrics.load_ivtff_lines(SHARED / "ZL3b-n.txt")
    uni_l, bi_l = build_letter_models(lines)
    uni_w, bi_w = build_word_models(lines)
    ref = metrics.compute(lines, "eva", nperm=9, seed=metrics.SEED)
    out = {"reference": {"h1": ref["h1"], "h2": ref["h2"],
                         "F4_informative_check": ref["mi_within"]["Delta"],
                         "F7": ref["pos"]["NMI"]}, "runs": {}}
    for r in range(REPS):
        rng = np.random.default_rng(SEED + r)
        b0 = gen_letters(lines, uni_l, bi_l, 0, rng)
        b1 = gen_letters(lines, uni_l, bi_l, 1, rng)
        b2 = gen_words(lines, uni_w, bi_w, 0, rng)
        b3 = gen_words(lines, uni_w, bi_w, 1, rng)
        h1_0, _ = metrics.char_entropies([metrics.split_glyphs(w) for ln in b0 for w in ln])
        _, h2_1 = metrics.char_entropies([metrics.split_glyphs(w) for ln in b1 for w in ln])
        run = {"rep": r,
               "B0_h1": h1_0, "B1_h2": h2_1,
               "B2_F4": f4_of(b2, rng), "B3_F4": f4_of(b3, rng),
               "B3_F7": metrics.position_nmi(b3)["NMI"],
               "B2_F7": metrics.position_nmi(b2)["NMI"]}
        out["runs"][str(r)] = run
        (DATA / "ladder_results.json").write_text(json.dumps(out, indent=1))
        print(run, flush=True)


if __name__ == "__main__":
    main()
