#!/usr/bin/env python3
"""G3 positional null: shared statistics.

Same definitions as wave2/e1-bounds/src/vstats.py and wave3/c4-battery/src/features.py:
greedy EVA glyph split, plug-in mutual information, within-group permutation,
within-line / across-break boundary pairs, h2 and word entropy.
"""
from __future__ import annotations

import math

import numpy as np

MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")


# --------------------------------------------------------------------------
# Glyphs
# --------------------------------------------------------------------------
def split_glyphs(word: str):
    """Greedy longest-match EVA glyph split."""
    out = []
    i = 0
    while i < len(word):
        for m in MULTI:
            if word.startswith(m, i):
                out.append(m)
                i += len(m)
                break
        else:
            out.append(word[i])
            i += 1
    return out


# --------------------------------------------------------------------------
# Entropies / MI
# --------------------------------------------------------------------------
def entropy(counts) -> float:
    c = np.asarray(counts, dtype=np.float64)
    n = c.sum()
    if n <= 0:
        return 0.0
    p = c[c > 0] / n
    return float(-(p * np.log2(p)).sum())


def mi_pairs(x: np.ndarray, y: np.ndarray, k: int) -> float:
    """Plug-in mutual information in bits for integer-coded paired samples."""
    n = len(x)
    if n == 0:
        return 0.0
    joint = np.bincount(x * k + y, minlength=k * k).reshape(k, k).astype(np.float64)
    p = joint / n
    px = p.sum(axis=1)
    py = p.sum(axis=0)
    outer = np.outer(px, py)
    mask = p > 0
    return float(np.sum(p[mask] * np.log2(p[mask] / outer[mask])))


def encode_shared(xs, ys):
    """Map two glyph sequences to integer codes over one shared vocabulary."""
    vocab = {}
    xi = np.fromiter((vocab.setdefault(g, len(vocab)) for g in xs), dtype=np.int64, count=len(xs))
    yi = np.fromiter((vocab.setdefault(g, len(vocab)) for g in ys), dtype=np.int64, count=len(ys))
    return xi, yi, len(vocab)


# --------------------------------------------------------------------------
# Pair structures
# --------------------------------------------------------------------------
def boundary_pairs(lines):
    """Adjacent-word pairs inside lines: (i, i+1) flat indices, line id."""
    pi, pj, g = [], [], []
    offset = 0
    for li, ln in enumerate(lines):
        n = len(ln)
        for i in range(n - 1):
            pi.append(offset + i)
            pj.append(offset + i + 1)
            g.append(li)
        offset += n
    return np.array(pi, dtype=np.int64), np.array(pj, dtype=np.int64), np.array(g, dtype=np.int64)


def break_pairs(lines):
    """Across-line-break pairs: last token of line j, first token of line j+1."""
    pi, pj = [], []
    offset = 0
    starts = []
    for ln in lines:
        starts.append(offset)
        offset += len(ln)
    for j in range(len(lines) - 1):
        pi.append(starts[j] + len(lines[j]) - 1)
        pj.append(starts[j + 1])
    return np.array(pi, dtype=np.int64), np.array(pj, dtype=np.int64)


# --------------------------------------------------------------------------
# Permutations
# --------------------------------------------------------------------------
def within_group_shuffle(values: np.ndarray, groups: np.ndarray, rng) -> np.ndarray:
    """Uniformly permute values within each group (C4 implementation)."""
    o1 = np.lexsort((rng.random(len(values)), groups))
    o2 = np.lexsort((rng.random(len(values)), groups))
    out = np.empty_like(values)
    out[o1] = values[o2]
    return out


def delta_mi(a: np.ndarray, b: np.ndarray, k: int, n_perm: int, rng, groups=None) -> dict:
    """Observed MI minus permutation mean. groups given -> shuffle b within groups."""
    obs = mi_pairs(a, b, k)
    null = np.empty(n_perm, dtype=np.float64)
    if groups is None:
        for i in range(n_perm):
            null[i] = mi_pairs(a, rng.permutation(b), k)
    else:
        for i in range(n_perm):
            null[i] = mi_pairs(a, within_group_shuffle(b, groups, rng), k)
    return {
        "obs": float(obs),
        "null_mean": float(null.mean()),
        "null_sd": float(null.std(ddof=1)) if n_perm > 1 else float("nan"),
        "delta": float(obs - null.mean()),
        "p": float((1.0 + np.sum(null >= obs)) / (n_perm + 1.0)),
        "n_perm": int(n_perm),
    }


def char_entropies(glyph_words):
    """h1, h2 = H(g_{i+1} | g_i) over within-word adjacent glyph pairs."""
    uni, bi, prev = {}, {}, {}
    for gs in glyph_words:
        for g in gs:
            uni[g] = uni.get(g, 0) + 1
        for x, y in zip(gs, gs[1:]):
            bi[(x, y)] = bi.get((x, y), 0) + 1
            prev[x] = prev.get(x, 0) + 1
    return entropy(list(uni.values())), entropy(list(bi.values())) - entropy(list(prev.values()))
