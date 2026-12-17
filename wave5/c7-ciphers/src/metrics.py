#!/usr/bin/env python3
"""C7 cipher families: metric definitions.

Implements the four features used in this workstream, following the
definitions of wave3/c4-battery (F1 h2 char, F4 MI within line, F5 MI across
break, F7 position NMI) and wave2/b6-line-grammar (suffix classes and line
positions), adapted from that project code (same project, 2026-12-16).

All statistics are computed on glyph sequences. "Glyphs" are EVA glyph units
(longest match over cth ckh cph cfh ch sh, else single characters) for
EVA-like corpora, or single letters for letter-alphabet corpora.
"""
from __future__ import annotations

import math

import numpy as np

EVA_MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")
SUFFIXES = ("edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in")
POSITIONS = ("first", "second", "middle", "penult", "last")
SEED = 20261216
NPERM = 499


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


def glyphs_of_func(glyph_kind):
    if glyph_kind == "eva":
        return split_glyphs
    return lambda w: list(w)


def entropy(counts):
    counts = np.asarray(counts, dtype=float)
    total = counts.sum()
    if total <= 0:
        return 0.0
    p = counts[counts > 0] / total
    return float(-(p * np.log2(p)).sum())


def mi_pairs(a, b, k):
    n = len(a)
    if n < 2:
        return 0.0
    joint = np.bincount(a * k + b, minlength=k * k).reshape(k, k).astype(float)
    pa = joint.sum(1) / n
    pb = joint.sum(0) / n
    pj = joint / n
    nz = pj > 0
    return float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())


def within_group_shuffle(values, groups, rng):
    """Uniformly permute values within each group (two independent sortings)."""
    o1 = np.lexsort((rng.random(len(values)), groups))
    o2 = np.lexsort((rng.random(len(values)), groups))
    out = np.empty_like(values)
    out[o1] = values[o2]
    return out


def encode(seq):
    vocab = {}
    out = []
    for x in seq:
        if x not in vocab:
            vocab[x] = len(vocab)
        out.append(vocab[x])
    return np.array(out, dtype=int), len(vocab)


def char_entropies(words):
    """F1: H(g_{i+1} | g_i) over within-word glyph pairs, plug-in bits."""
    uni, bi, prev = {}, {}, {}
    for gs in words:
        for g in gs:
            uni[g] = uni.get(g, 0) + 1
        for x, y in zip(gs, gs[1:]):
            bi[(x, y)] = bi.get((x, y), 0) + 1
            prev[x] = prev.get(x, 0) + 1
    h1 = entropy(list(uni.values()))
    h2 = entropy(list(bi.values())) - entropy(list(prev.values()))
    return h1, h2


def boundary_pairs(lines, glyphs_of):
    """Adjacent-word pairs inside lines: (last glyph of w_i, first of w_{i+1})."""
    a, b, line_id = [], [], []
    for li, ln in enumerate(lines):
        ws = [glyphs_of(w) for w in ln]
        for w1, w2 in zip(ws, ws[1:]):
            if w1 and w2:
                a.append(w1[-1])
                b.append(w2[0])
                line_id.append(li)
    return a, b, np.array(line_id, dtype=int)


def break_pairs(lines, glyphs_of):
    """Across-break pairs: last glyph of last word of line j, first glyph of
    first word of line j+1."""
    a, b = [], []
    for l1, l2 in zip(lines, lines[1:]):
        w1 = [x for x in (glyphs_of(w) for w in l1) if x]
        w2 = [x for x in (glyphs_of(w) for w in l2) if x]
        if w1 and w2:
            a.append(w1[-1][-1])
            b.append(w2[0][0])
    return a, b


def suffix_class(w):
    for s in SUFFIXES:
        if w.endswith(s) and len(w) > len(s):
            return s
    return "other"


def position_classes(lines):
    """(word, position label) for every word in lines with >= 5 words."""
    S, P = [], []
    for ln in lines:
        n = len(ln)
        if n < 5:
            continue
        for i, w in enumerate(ln):
            if i == 0:
                pos = "first"
            elif i == 1:
                pos = "second"
            elif i == n - 1:
                pos = "last"
            elif i == n - 2:
                pos = "penult"
            else:
                pos = "middle"
            S.append(w)
            P.append(pos)
    return S, P


def _nmi_from_codes(a, b, cats_b):
    ka = max(a) + 1
    kb = max(b) + 1
    joint = np.zeros((ka, kb))
    np.add.at(joint, (a, b), 1)
    n = joint.sum()
    pa = joint.sum(1) / n
    pb = joint.sum(0) / n
    pj = joint / n
    nz = pj > 0
    mi = float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())
    hs, hp = entropy(joint.sum(1)), entropy(joint.sum(0))
    return {
        "NMI": mi / math.sqrt(hs * hp) if hs and hp else float("nan"),
        "I_over_Hs": mi / hs if hs else float("nan"),
        "MI": mi, "H_s": hs, "H_p": hp, "N_pos": int(n),
        "n_classes": int(ka),
    }


def position_nmi(lines, scheme="suffix"):
    """F7: I(class; position) / sqrt(H(class) H(position)), normalized NMI.

    scheme 'suffix'  : EVA suffix classes of b6-line-grammar (EVA corpora only).
    scheme 'lastglyph': class = last glyph of the word (works for any alphabet).
    """
    words, pos = position_classes(lines)
    if not words:
        return {"NMI": float("nan"), "I_over_Hs": float("nan"), "MI": 0.0,
                "H_s": 0.0, "H_p": 0.0, "N_pos": 0, "n_classes": 0}
    if scheme == "suffix":
        cls = [suffix_class(w) for w in words]
    elif scheme == "lastglyph":
        cls = [(w[-1] if w else "") for w in words]
    else:
        raise ValueError(scheme)
    cats = sorted(set(cls))
    ci = {c: i for i, c in enumerate(cats)}
    pi = {p: i for i, p in enumerate(POSITIONS)}
    a = np.array([ci[x] for x in cls], dtype=int)
    b = np.array([pi[x] for x in pos], dtype=int)
    return _nmi_from_codes(a, b, POSITIONS)


def compute(lines, glyph_kind="eva", nperm=NPERM, seed=SEED):
    """Compute F1, F4, F5, F7a, F7b for a corpus of token lines."""
    glyphs_of = glyphs_of_func(glyph_kind)
    words = [glyphs_of(w) for ln in lines for w in ln]
    h1, h2 = char_entropies(words)
    rng = np.random.default_rng(seed)
    res = {"h1": h1, "h2": h2, "N_words": len(words),
           "N_lines": len(lines),
           "mean_len": float(np.mean([len(w) for w in words])) if words else float("nan")}

    # F4 within-line boundary MI, permutation-corrected
    a, b, lid = boundary_pairs(lines, glyphs_of)
    a, ka = encode(a)
    b, kb = encode(b)
    k = max(ka, kb)
    obs = mi_pairs(a, b, k)
    null = np.empty(nperm)
    for i in range(nperm):
        null[i] = mi_pairs(a, within_group_shuffle(b, lid, rng), k)
    ha, hb = entropy(np.bincount(a, minlength=k)), entropy(np.bincount(b, minlength=k))
    res["mi_within"] = {
        "Delta": obs - null.mean(), "obs": obs, "null_mean": float(null.mean()),
        "p": float((1 + np.sum(null >= obs)) / (nperm + 1)),
        "norm": (obs - null.mean()) / min(ha, hb) if min(ha, hb) else float("nan"),
        "n_pairs": int(len(a)),
    }

    # F5 across-break MI, permutation-corrected
    a2, b2 = break_pairs(lines, glyphs_of)
    if len(a2) >= 5:
        a2, ka2 = encode(a2)
        b2, kb2 = encode(b2)
        k2 = max(ka2, kb2)
        obs2 = mi_pairs(a2, b2, k2)
        null2 = np.empty(nperm)
        for i in range(nperm):
            null2[i] = mi_pairs(a2, rng.permutation(b2), k2)
        ha2, hb2 = entropy(np.bincount(a2, minlength=k2)), entropy(np.bincount(b2, minlength=k2))
        res["mi_break"] = {
            "Delta": obs2 - null2.mean(), "obs": obs2, "null_mean": float(null2.mean()),
            "p": float((1 + np.sum(null2 >= obs2)) / (nperm + 1)),
            "norm": (obs2 - null2.mean()) / min(ha2, hb2) if min(ha2, hb2) else float("nan"),
            "n_pairs": int(len(a2)),
        }
    else:
        res["mi_break"] = {"Delta": float("nan"), "n_pairs": int(len(a2))}

    res["pos_suffix"] = position_nmi(lines, "suffix")
    res["pos_lastglyph"] = position_nmi(lines, "lastglyph")
    return res
