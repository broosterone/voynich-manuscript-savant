#!/usr/bin/env python3
"""Statistics shared with E1/G3 (same definitions, standalone copy)."""
from __future__ import annotations
import numpy as np

MULTI = ('cth','ckh','cph','cfh','ch','sh')

def split_glyphs(word: str):
    out, i = [], 0
    while i < len(word):
        for m in MULTI:
            if word.startswith(m, i):
                out.append(m); i += len(m); break
        else:
            out.append(word[i]); i += 1
    return out

def entropy(counts) -> float:
    c = np.asarray(counts, dtype=np.float64)
    n = c.sum()
    if n <= 0: return 0.0
    p = c[c > 0] / n
    return float(-(p * np.log2(p)).sum())

def mi_pairs(x: np.ndarray, y: np.ndarray, k: int) -> float:
    n = len(x)
    if n == 0: return 0.0
    joint = np.bincount(x * k + y, minlength=k*k).reshape(k, k).astype(np.float64)
    p = joint / n
    px, py = p.sum(axis=1), p.sum(axis=0)
    outer = np.outer(px, py)
    mask = p > 0
    return float(np.sum(p[mask] * np.log2(p[mask] / outer[mask])))

def encode_shared(xs, ys):
    vocab = {}
    xi = np.fromiter((vocab.setdefault(g, len(vocab)) for g in xs), dtype=np.int64, count=len(xs))
    yi = np.fromiter((vocab.setdefault(g, len(vocab)) for g in ys), dtype=np.int64, count=len(ys))
    return xi, yi, len(vocab)

def boundary_pairs(lines):
    pi, pj, g = [], [], []
    offset = 0
    for li, ln in enumerate(lines):
        for i in range(len(ln)-1):
            pi.append(offset+i); pj.append(offset+i+1); g.append(li)
        offset += len(ln)
    return np.array(pi, np.int64), np.array(pj, np.int64), np.array(g, np.int64)

def within_group_shuffle(values, groups, rng):
    o1 = np.lexsort((rng.random(len(values)), groups))
    o2 = np.lexsort((rng.random(len(values)), groups))
    out = np.empty_like(values)
    out[o1] = values[o2]
    return out

def delta_mi(a, b, k, n_perm, rng, groups=None):
    obs = mi_pairs(a, b, k)
    null = np.empty(n_perm)
    for i in range(n_perm):
        bb = rng.permutation(b) if groups is None else within_group_shuffle(b, groups, rng)
        null[i] = mi_pairs(a, bb, k)
    return {'obs': float(obs), 'null_mean': float(null.mean()),
            'null_sd': float(null.std(ddof=1)) if n_perm > 1 else float('nan'),
            'delta': float(obs - null.mean()),
            'p': float((1.0 + np.sum(null >= obs)) / (n_perm + 1.0)), 'n_perm': int(n_perm)}

def s_dep(lines, n_perm=99, seed=20261216):
    """E1/G3 S_dep: Delta I(last glyph of w_i; first glyph of w_{i+1})."""
    pi, pj, g = boundary_pairs(lines)
    flat = [w for ln in lines for w in ln]
    gl = [split_glyphs(w) for w in flat]
    A = [gl[i][-1] for i in pi]
    B = [gl[j][0] for j in pj]
    a, b, k = encode_shared(A, B)
    return delta_mi(a, b, k, n_perm, np.random.default_rng(seed), groups=g)

def char_entropies(glyph_words):
    uni, bi, prev = {}, {}, {}
    for gs in glyph_words:
        for g in gs: uni[g] = uni.get(g, 0) + 1
        for x, y in zip(gs, gs[1:]):
            bi[(x, y)] = bi.get((x, y), 0) + 1
            prev[x] = prev.get(x, 0) + 1
    return entropy(list(uni.values())), entropy(list(bi.values())) - entropy(list(prev.values()))

def nmi_from_codes(s, p):
    mi = mi_pairs(s, p, max(s.max(), p.max()) + 1)
    return mi / entropy(np.bincount(s))
