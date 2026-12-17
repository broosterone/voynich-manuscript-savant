"""S_dep estimator, re-implemented from the definition of wave2/e1-bounds.

S_dep: for adjacent word pairs in a line, A = last glyph of word i and
B = first glyph of word i+1.  Delta = I(A;B)_obs - mean I(A;B)_perm over
within-line permutations of B.  Normalised coupling = Delta / min(H(A), H(B)).

The implementation reproduces the published known answers
(ZL Delta = 0.1800, Latin Caesar Delta = 0.0319).
"""
from __future__ import annotations

import numpy as np

SEED = 20261217
N_PERM = 999


def mi_counts(x, y, kx, ky):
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


def entropy_bits(counts):
    counts = np.asarray(counts, dtype=np.float64)
    p = counts[counts > 0] / counts.sum()
    return float(-(p * np.log2(p)).sum())


def _encode_many(*seqs):
    """Shared-vocabulary integer coding of several glyph sequences.

    Explicit loops: a generator expression that mutates its closure dict is
    miscompiled by CPython 3.14 (stale len(vocab) in a later fromiter).
    """
    vocab = {}
    out = []
    for s in seqs:
        arr = np.empty(len(s), dtype=np.int64)
        for i, g in enumerate(s):
            arr[i] = vocab.setdefault(g, len(vocab))
        out.append(arr)
    return out, len(vocab)


def encode_pairs(xs, ys):
    """Map glyph strings to shared integer codes."""
    (xi, yi), k = _encode_many(xs, ys)
    return xi, yi, k


def dep_pairs(lines):
    """Adjacent word pairs within lines: (last glyph of w_i, first of w_{i+1}, line id)."""
    a, b, lid = [], [], []
    for li, words in enumerate(lines):
        for i in range(len(words) - 1):
            a.append(words[i][-1])
            b.append(words[i + 1][0])
            lid.append(li)
    return a, b, np.asarray(lid, dtype=np.int64)


def sdep_from_pairs(x, y, lid, n_perm=N_PERM, seed=SEED):
    """S_dep on integer-coded pairs x (last glyph), y (first glyph), lid (line)."""
    rng = np.random.default_rng(seed)
    kx = int(x.max()) + 1 if len(x) else 0
    ky = int(y.max()) + 1 if len(y) else 0
    k = max(kx, ky)
    i_obs = mi_counts(x, y, k, k)
    h_a = entropy_bits(np.bincount(x, minlength=k))
    h_b = entropy_bits(np.bincount(y, minlength=k))
    order = np.argsort(lid, kind="stable")
    xs, ys, ls = x[order], y[order], lid[order]
    perms = np.empty(n_perm)
    for t in range(n_perm):
        r = rng.random(len(ys))
        idx = np.lexsort((r, ls))
        perms[t] = mi_counts(xs, ys[idx], k, k)
    delta = i_obs - perms.mean()
    return {
        "pairs": int(len(x)),
        "lines": int(len(np.unique(lid))),
        "units_A": int(len(np.unique(x))),
        "units_B": int(len(np.unique(y))),
        "I_obs": float(i_obs),
        "I_perm_mean": float(perms.mean()),
        "perm_sd": float(perms.std(ddof=1)),
        "Delta": float(delta),
        "normalised": float(delta / min(h_a, h_b)) if min(h_a, h_b) > 0 else None,
        "H_A": float(h_a),
        "H_B": float(h_b),
        "p_perm": float((1 + (perms >= i_obs).sum()) / (1 + n_perm)),
    }


def sdep(lines, n_perm=N_PERM, seed=SEED):
    """S_dep on lines of tokens (token = list of glyph units)."""
    a, b, lid = dep_pairs(lines)
    x, y, _ = encode_pairs(a, b)
    return sdep_from_pairs(x, y, lid, n_perm=n_perm, seed=seed)


def paired_bootstrap(lines_a, lines_b, n_boot=499, seed=SEED, fixed_null=None):
    """Paired line bootstrap of Delta(b) - Delta(a).

    lines_a, lines_b: parallel line lists (same number of lines and words per
    line, different glyph streams).  In every resample the observed MI of both
    streams is recomputed on the same resampled lines; the permutation null is
    held fixed at its full-data value (amendment 1).
    """
    rng = np.random.default_rng(seed)
    aA, bA, lidA = dep_pairs(lines_a)
    aB, bB, _ = dep_pairs(lines_b)
    (xA, yA, xB, yB), k = _encode_many(aA, bA, aB, bB)
    n_lines = int(lidA.max()) + 1
    if fixed_null is None:
        fixed_null = (0.0, 0.0)
    null_a, null_b = fixed_null
    line_idx = [np.flatnonzero(lidA == li) for li in range(n_lines)]
    diffs = np.empty(n_boot)
    for t in range(n_boot):
        draw = rng.integers(0, n_lines, n_lines)
        ia = np.concatenate([line_idx[j] for j in draw])
        delta_a = mi_counts(xA[ia], yA[ia], k, k) - null_a
        delta_b = mi_counts(xB[ia], yB[ia], k, k) - null_b
        diffs[t] = delta_b - delta_a
    lo, hi = np.percentile(diffs, [0.5, 99.5])
    return {
        "n_boot": n_boot,
        "mean_diff": float(diffs.mean()),
        "ci99_lo": float(lo),
        "ci99_median": float(np.median(diffs)),
        "ci99_hi": float(hi),
        "p_boot_two_sided": float(2 * min((diffs <= 0).mean(), (diffs >= 0).mean())),
    }
