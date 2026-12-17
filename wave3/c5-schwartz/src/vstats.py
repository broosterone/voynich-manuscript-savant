#!/usr/bin/env python3
"""E1 bounds: shared statistics.

Glyph parsing, plug-in mutual information, permutation tests and bootstrap
CIs for the two pre-registered statistics (edge-glyph coupling S_edge and
within-line word dependency S_dep). See ../PRE-REGISTRATION.md.
"""
from __future__ import annotations

import json

import numpy as np

MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")
BAD_CHARS = set("@?<>0123456789")


# --------------------------------------------------------------------------
# Glyph parsing (pre-registered rules)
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


def valid_token(tok: str) -> bool:
    return bool(tok) and not any(c in BAD_CHARS for c in tok)


def tokenize_words(words):
    """Word strings -> list of glyph lists, dropping invalid/empty tokens."""
    out = []
    for w in words:
        w = w.strip()
        if not valid_token(w):
            continue
        g = split_glyphs(w.lower())
        if g:
            out.append(g)
    return out


def load_tokens_jsonl(path):
    """wave1/b1-corpus tokens_*.jsonl -> list of lines of glyph lists."""
    lines = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            glyphs = tokenize_words(rec.get("tokens", []))
            if glyphs:
                lines.append(glyphs)
    return lines


def load_text_lines(path):
    """Whitespace-tokenised text file -> list of lines of glyph lists."""
    lines = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            glyphs = tokenize_words(line.split())
            if glyphs:
                lines.append(glyphs)
    return lines


def count_words(lines) -> int:
    return sum(len(line) for line in lines)


# --------------------------------------------------------------------------
# Mutual information
# --------------------------------------------------------------------------
def mi_counts(x, y, kx, ky) -> float:
    """Plug-in mutual information in bits for integer-coded paired samples."""
    n = len(x)
    if n == 0:
        return 0.0
    joint = np.bincount(x * ky + y, minlength=kx * ky).reshape(kx, ky).astype(np.float64)
    p = joint / n
    px = p.sum(axis=1)
    py = p.sum(axis=0)
    outer = np.outer(px, py)
    mask = p > 0
    return float(np.sum(p[mask] * np.log2(p[mask] / outer[mask])))


def encode_pairs(xs, ys):
    """Map glyph strings to shared integer codes."""
    vocab = {}
    xi = np.fromiter((vocab.setdefault(g, len(vocab)) for g in xs), dtype=np.int64, count=len(xs))
    yi = np.fromiter((vocab.setdefault(g, len(vocab)) for g in ys), dtype=np.int64, count=len(ys))
    return xi, yi, len(vocab)


# --------------------------------------------------------------------------
# Statistic data
# --------------------------------------------------------------------------
def edge_data(lines):
    """Words with >= 3 glyphs: first glyph, last glyph, length bucket."""
    f, l, b = [], [], []
    for words in lines:
        for w in words:
            if len(w) >= 3:
                f.append(w[0])
                l.append(w[-1])
                b.append(min(len(w), 8))
    return f, l, np.asarray(b, dtype=np.int64)


def dep_data(lines):
    """Adjacent word pairs within lines: (last glyph of w_i, first of w_{i+1}, line id)."""
    a, b, g = [], [], []
    for li, words in enumerate(lines):
        for i in range(len(words) - 1):
            a.append(words[i][-1])
            b.append(words[i + 1][0])
            g.append(li)
    return a, b, np.asarray(g, dtype=np.int64)


def prepare(lines, kind):
    """Return x, y, groups, k, stat_fn for kind in {'edge','dep'}."""
    if kind == "edge":
        f, l, b = edge_data(lines)
        x, y, k = encode_pairs(f, l)
        groups = b
        n = len(x)

        def stat(xx, yy, gg):
            total = 0.0
            for bucket in np.unique(gg):
                m = gg == bucket
                total += (m.sum() / n) * mi_counts(xx[m], yy[m], k, k)
            return total

        return x, y, groups, k, stat
    if kind == "dep":
        a, b, g = dep_data(lines)
        x, y, k = encode_pairs(a, b)
        groups = g

        def stat(xx, yy, gg):
            return mi_counts(xx, yy, k, k)

        return x, y, groups, k, stat
    raise ValueError(kind)


def group_order(groups):
    """Positions sorted by group (stable)."""
    return np.argsort(groups, kind="stable")


def permute_within_groups(rng, groups, values, pos=None):
    """Permute values within each group, preserving group membership.

    groups are non-negative integers; a uniform key in [0, 1) is added, so
    argsort(groups + key) is a random order within each group segment. Values
    are then re-assigned to the fixed segment positions pos = argsort(groups).
    """
    if pos is None:
        pos = group_order(groups)
    order = np.argsort(groups + rng.random(len(values)), kind="stable")
    out = np.empty_like(values)
    out[pos] = values[order]
    return out


def delta_test(rng, lines, kind, n_perm=999):
    """Observed MI, permutation null mean, bias-corrected delta and p-value."""
    x, y, groups, k, stat = prepare(lines, kind)
    obs = stat(x, y, groups)
    null = np.empty(n_perm, dtype=np.float64)
    pos = group_order(groups)
    for i in range(n_perm):
        yp = permute_within_groups(rng, groups, y, pos)
        null[i] = stat(x, yp, groups)
    p = (1.0 + float(np.sum(null >= obs))) / (n_perm + 1.0)
    return {
        "kind": kind,
        "n": int(len(x)),
        "n_perm": int(n_perm),
        "obs_mi": float(obs),
        "null_mean": float(null.mean()),
        "null_sd": float(null.std(ddof=1)),
        "delta": float(obs - null.mean()),
        "p": float(p),
    }


def bootstrap_delta(rng, lines, kind, n_boot=1000, n_perm_boot=10):
    """Line-level bootstrap 99% CI of the bias-corrected delta."""
    n = len(lines)
    vals = np.empty(n_boot, dtype=np.float64)
    for i in range(n_boot):
        idx = rng.integers(0, n, n)
        sample = [lines[j] for j in idx]
        x, y, groups, k, stat = prepare(sample, kind)
        obs = stat(x, y, groups)
        null = 0.0
        for _ in range(n_perm_boot):
            yp = permute_within_groups(rng, groups, y)
            null += stat(x, yp, groups)
        vals[i] = obs - null / n_perm_boot
    lo, mid, hi = np.percentile(vals, [0.5, 50.0, 99.5])
    return {"boot_mean": float(vals.mean()), "ci99_lo": float(lo), "ci99_median": float(mid), "ci99_hi": float(hi)}


def normalised(delta, x, y, k):
    """Secondary: delta / min(H(x), H(y))."""
    def ent(v):
        p = np.bincount(v, minlength=k).astype(float)
        p = p[p > 0] / p.sum()
        return float(-(p * np.log2(p)).sum())
    denom = min(ent(x), ent(y))
    return float(delta / denom) if denom > 0 else float("nan")
