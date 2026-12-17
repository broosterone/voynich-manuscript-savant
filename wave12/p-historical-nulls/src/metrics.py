#!/usr/bin/env python3
"""The six pre-registered statistics, reusing the definitions of wave3/C4.

1 h2                 H(g_{i+1} | g_i) over within-word adjacent glyph pairs
2 word entropy       H(word), plug-in, plus Miller-Madow corrected value
3 within-line MI     Delta = MI(last glyph w_i, first glyph w_{i+1})
                            - mean over within-line permutations
4 edge coupling      Delta = length-bucket CMI(first glyph, last glyph)
                            - mean over within-bucket permutations
5 hapax rate         fraction of vocabulary types occurring exactly once
6 position NMI       NMI(position class, suffix class)

Suffix class has two versions: the language-neutral final bigram (primary)
and the EVA suffix list used in earlier waves (secondary).
"""
from __future__ import annotations

import math

import numpy as np

EVA_MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")
EVA_SUFFIXES = ("edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in")
SEED = 20261216
NPERM = 199


# --------------------------------------------------------------------------
# Glyphs
# --------------------------------------------------------------------------
def split_eva(word: str):
    """Greedy longest-match EVA glyph split."""
    out, i = [], 0
    while i < len(word):
        for g in EVA_MULTI:
            if word.startswith(g, i):
                out.append(g)
                i += len(g)
                break
        else:
            out.append(word[i])
            i += 1
    return out


def char_glyphs(word: str):
    return list(word)


# --------------------------------------------------------------------------
# Entropies / MI
# --------------------------------------------------------------------------
def entropy(counts) -> float:
    counts = np.asarray(counts, dtype=float)
    total = counts.sum()
    if total <= 0:
        return 0.0
    p = counts[counts > 0] / total
    return float(-(p * np.log2(p)).sum())


def mi_pairs(a, b, k) -> float:
    n = len(a)
    if n < 2:
        return 0.0
    joint = np.bincount(a * k + b, minlength=k * k).reshape(k, k).astype(float)
    pa = joint.sum(1) / n
    pb = joint.sum(0) / n
    pj = joint / n
    nz = pj > 0
    return float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())


def cmi_buckets(f, l, bucket, k) -> float:
    n = len(f)
    total = 0.0
    for val in np.unique(bucket):
        m = bucket == val
        if m.sum() < 2:
            continue
        total += m.sum() / n * mi_pairs(f[m], l[m], k)
    return float(total)


def within_group_shuffle(values, groups, rng):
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


def char_entropies(glyph_words):
    uni, bi, prev = {}, {}, {}
    for gs in glyph_words:
        for g in gs:
            uni[g] = uni.get(g, 0) + 1
        for x, y in zip(gs, gs[1:]):
            bi[(x, y)] = bi.get((x, y), 0) + 1
            prev[x] = prev.get(x, 0) + 1
    h1 = entropy(list(uni.values()))
    h2 = entropy(list(bi.values())) - entropy(list(prev.values()))
    return h1, h2


# --------------------------------------------------------------------------
# Pair structures
# --------------------------------------------------------------------------
def boundary_pairs(lines, glyphs_of):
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
    a, b = [], []
    for l1, l2 in zip(lines, lines[1:]):
        w1 = [glyphs_of(w) for w in l1]
        w2 = [glyphs_of(w) for w in l2]
        w1 = [x for x in w1 if x]
        w2 = [x for x in w2 if x]
        if w1 and w2:
            a.append(w1[-1][-1])
            b.append(w2[0][0])
    return a, b


def edge_pairs(lines, glyphs_of):
    f, l, bucket = [], [], []
    for ln in lines:
        for w in ln:
            gs = glyphs_of(w)
            if len(gs) >= 3:
                f.append(gs[0])
                l.append(gs[-1])
                bucket.append(min(len(gs), 8))
    return f, l, np.array(bucket)


# --------------------------------------------------------------------------
# Position NMI
# --------------------------------------------------------------------------
def position_classes(n: int):
    out = []
    for i in range(n):
        if i == 0:
            out.append("first")
        elif i == 1:
            out.append("second")
        elif i == n - 1:
            out.append("last")
        elif i == n - 2:
            out.append("penult")
        else:
            out.append("middle")
    return out


def suffix_eva(w):
    for s in EVA_SUFFIXES:
        if w.endswith(s) and len(w) > len(s):
            return s
    return "other"


def suffix_bigram(w):
    return w[-2:] if len(w) >= 2 else w


def position_nmi(lines, suffix_fn, min_len=5):
    S, P = [], []
    for ln in lines:
        n = len(ln)
        if n < min_len:
            continue
        for i, w in enumerate(ln):
            S.append(suffix_fn(w))
            P.append(position_classes(n).__getitem__(i))
    s_cats = sorted(set(S))
    p_cats = ["first", "second", "middle", "penult", "last"]
    si = {s: i for i, s in enumerate(s_cats)}
    pi = {p: i for i, p in enumerate(p_cats)}
    a = np.array([si[x] for x in S])
    b = np.array([pi[x] for x in P])
    joint = np.zeros((len(s_cats), len(p_cats)))
    np.add.at(joint, (a, b), 1)
    n = joint.sum()
    pa = joint.sum(1) / n
    pb = joint.sum(0) / n
    pj = joint / n
    nz = pj > 0
    mi = float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())
    hs, hp = entropy(joint.sum(1)), entropy(joint.sum(0))
    return {"NMI": mi / math.sqrt(hs * hp) if hs and hp else float("nan"),
            "MI": mi, "H_s": hs, "H_p": hp, "N_pos": int(n)}


# --------------------------------------------------------------------------
# Main computation
# --------------------------------------------------------------------------
def compute(lines, glyphs_of=char_glyphs, seed=SEED, nperm=NPERM, pos=True):
    words = [w for ln in lines for w in ln]
    wc = {}
    for w in words:
        wc[w] = wc.get(w, 0) + 1
    n = len(words)
    V = len(wc)

    h1, h2 = char_entropies([glyphs_of(w) for w in words])
    hw = entropy(list(wc.values()))
    res = {
        "N": n, "V": V, "h1": h1, "h2": h2, "H_word": hw,
        "H_word_mm": hw + (V - 1) / (2 * n * math.log(2)) if n else float("nan"),
        "H_word_norm": hw / math.log2(V) if V > 1 else float("nan"),
        "hapax_rate": sum(1 for c in wc.values() if c == 1) / V if V else float("nan"),
        "hapax_token_share": sum(1 for c in wc.values() if c == 1) / n if n else float("nan"),
        "mean_len": float(np.mean([len(glyphs_of(w)) for w in words])) if words else float("nan"),
    }

    rng = np.random.default_rng(seed)

    # within-line MI
    a, b, lid = boundary_pairs(lines, glyphs_of)
    ai, ka = encode(a)
    bi, kb = encode(b)
    k = max(ka, kb)
    if len(a) >= 10:
        obs = mi_pairs(ai, bi, k)
        null = np.empty(nperm)
        for i in range(nperm):
            null[i] = mi_pairs(ai, within_group_shuffle(bi, lid, rng), k)
        res["mi_within"] = {"Delta": float(obs - null.mean()), "obs": float(obs),
                            "null_mean": float(null.mean()),
                            "p": float((1 + np.sum(null >= obs)) / (nperm + 1)),
                            "n_pairs": int(len(a))}
    else:
        res["mi_within"] = {"Delta": float("nan"), "n_pairs": int(len(a))}

    # edge coupling
    f, l, bk = edge_pairs(lines, glyphs_of)
    fi, kf = encode(f)
    li, kl = encode(l)
    kk = max(kf, kl)
    if len(f) >= 10:
        obs3 = cmi_buckets(fi, li, bk, kk)
        null3 = np.empty(nperm)
        for i in range(nperm):
            null3[i] = cmi_buckets(fi, within_group_shuffle(li, bk, rng), bk, kk)
        res["edge"] = {"Delta": float(obs3 - null3.mean()), "obs": float(obs3),
                       "null_mean": float(null3.mean()),
                       "p": float((1 + np.sum(null3 >= obs3)) / (nperm + 1)),
                       "n_pairs": int(len(f))}
    else:
        res["edge"] = {"Delta": float("nan"), "n_pairs": int(len(f))}

    if pos:
        res["pos_bigram"] = position_nmi(lines, suffix_bigram)
        res["pos_eva"] = position_nmi(lines, suffix_eva)
    return res
