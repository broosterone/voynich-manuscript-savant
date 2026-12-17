#!/usr/bin/env python3
"""Independent implementation of the Montemurro-Zanette semantic information I_MZ.

I_MZ(w) = H_rand(w) - H_obs(w), where H_obs is the entropy of word w's counts
over text segments and H_rand is the expected entropy under uniform random
placement without replacement (multivariate hypergeometric null).

The mathematics follows Montemurro & Zanette (2013) as described in PR #7 of
alxbouchard/voynich-research (grammar_models.py). This code is ours; it was
written from the formula, not copied.

No file outside wave10/p-mz-test/ is read or written by this module except
the read-only corpora passed in by the caller.
"""
from __future__ import annotations

import math
from typing import Dict, List, Sequence, Tuple

import numpy as np
from scipy.special import gammaln


# --------------------------------------------------------------------------
# Entropy helpers
# --------------------------------------------------------------------------
def entropy_bits(counts: Sequence[float] | np.ndarray) -> float:
    """Shannon entropy in bits of a count vector (zeros ignored)."""
    arr = np.asarray(counts, dtype=np.float64)
    arr = arr[arr > 0.0]
    total = float(arr.sum())
    if total <= 0.0:
        return 0.0
    p = arr / total
    val = float(-np.sum(p * np.log2(p)))
    return 0.0 if (not math.isfinite(val) or val < 0.0) else val


def h_rand_exact(f: int, lengths: Sequence[int], N: int) -> float:
    """Exact E[H] for f occurrences placed uniformly at random (no replacement).

    By linearity of expectation over segments j:
      E[H] = -sum_j sum_k P(n_j = k) * (k/f) * log2(k/f),
    with n_j ~ Hypergeometric(N, L_j, f) marginally.
    """
    if f <= 1 or N <= 1 or len(lengths) <= 1:
        return 0.0
    lengths = np.asarray(lengths, dtype=np.int64)
    if f >= N:
        return entropy_bits(lengths)

    max_k = int(min(f, int(lengths.max())))
    if max_k <= 0:
        return 0.0

    ks = np.arange(1, max_k + 1, dtype=np.float64)
    w_k = -(ks / f) * np.log2(ks / f)

    L = lengths.astype(np.float64)[:, None]
    K = ks[None, :]
    NmL = float(N) - L
    fmK = float(f) - K
    valid = (K <= L) & (fmK >= 0.0) & (fmK <= NmL)
    if not np.any(valid):
        return 0.0

    log_denom = float(gammaln(N + 1) - gammaln(f + 1) - gammaln(N - f + 1))
    Lv = np.broadcast_to(L, valid.shape)[valid]
    Kv = np.broadcast_to(K, valid.shape)[valid]
    NLv = np.broadcast_to(NmL, valid.shape)[valid]
    fKv = np.broadcast_to(fmK, valid.shape)[valid]
    wv = np.broadcast_to(w_k[None, :], valid.shape)[valid]

    log_c1 = gammaln(Lv + 1) - gammaln(Kv + 1) - gammaln(Lv - Kv + 1)
    log_c2 = gammaln(NLv + 1) - gammaln(fKv + 1) - gammaln(NLv - fKv + 1)
    pmf = np.exp(np.clip(log_c1 + log_c2 - log_denom, -700.0, 0.0))
    val = float(np.sum(pmf * wv))
    return 0.0 if (not math.isfinite(val) or val < 0.0) else val


def h_rand_mc(f: int, lengths: Sequence[int], N: int, n_draws: int, rng: np.random.Generator) -> float:
    """Monte-Carlo E[H] for validation of h_rand_exact."""
    lengths = np.asarray(lengths, dtype=np.int64)
    bounds = np.cumsum(lengths)[:-1]
    vals = np.empty(n_draws, dtype=np.float64)
    for d in range(n_draws):
        pos = rng.choice(N, size=f, replace=False)
        seg = np.searchsorted(bounds, pos, side="right")
        vals[d] = entropy_bits(np.bincount(seg, minlength=len(lengths)))
    return float(vals.mean())


# --------------------------------------------------------------------------
# Segmentation and counting
# --------------------------------------------------------------------------
def segment_ids(lengths: Sequence[int]) -> np.ndarray:
    """Segment id of every token position."""
    return np.repeat(np.arange(len(lengths)), np.asarray(lengths, dtype=np.int64))


def page_lengths(pages: Sequence[str]) -> List[int]:
    """Lengths of consecutive runs of equal page labels (reading order)."""
    out: List[int] = []
    if not pages:
        return out
    cur, n = pages[0], 1
    for p in pages[1:]:
        if p == cur:
            n += 1
        else:
            out.append(n)
            cur, n = p, 1
    out.append(n)
    return out


def random_lengths_matching(lengths: Sequence[int], rng: np.random.Generator) -> List[int]:
    """A random permutation of the given segment-length multiset."""
    arr = np.array(lengths, dtype=np.int64)
    rng.shuffle(arr)
    return [int(x) for x in arr]


def counts_by_word(tokens: Sequence[str], seg_ids: np.ndarray, n_seg: int) -> Tuple[Dict[str, int], np.ndarray]:
    """Vocabulary and (V x P) count matrix in first-appearance order."""
    vocab: Dict[str, int] = {}
    ids = np.empty(len(tokens), dtype=np.int64)
    for i, t in enumerate(tokens):
        j = vocab.get(t)
        if j is None:
            j = len(vocab)
            vocab[t] = j
        ids[i] = j
    mat = np.zeros((len(vocab), n_seg), dtype=np.float64)
    np.add.at(mat, (ids, seg_ids), 1.0)
    return vocab, mat


# --------------------------------------------------------------------------
# I_MZ table and aggregates
# --------------------------------------------------------------------------
def imz_table(mat: np.ndarray, vocab: Dict[str, int], lengths: Sequence[int], N: int, min_freq: int) -> List[dict]:
    """Per-word I_MZ for words with frequency >= min_freq."""
    words = list(vocab.keys())
    freqs = mat.sum(axis=1)
    cache: Dict[int, float] = {}
    out: List[dict] = []
    for i, w in enumerate(words):
        f = int(freqs[i])
        if f < min_freq:
            continue
        if f not in cache:
            cache[f] = h_rand_exact(f, lengths, N)
        h_obs = entropy_bits(mat[i])
        out.append({"word": w, "freq": f, "h_obs": h_obs, "h_rand": cache[f], "imz": cache[f] - h_obs})
    return out


def summarize(entries: List[dict]) -> dict:
    """Aggregates of a per-word I_MZ table."""
    if not entries:
        return {"n_types": 0, "weighted_mean": 0.0, "mean": 0.0, "median": 0.0, "p90": 0.0, "frac_ge_0_5": 0.0}
    vals = np.array([e["imz"] for e in entries], dtype=np.float64)
    fr = np.array([e["freq"] for e in entries], dtype=np.float64)
    return {
        "n_types": len(entries),
        "n_tokens_covered": int(fr.sum()),
        "weighted_mean": float(np.sum(vals * fr) / np.sum(fr)),
        "mean": float(vals.mean()),
        "median": float(np.median(vals)),
        "p90": float(np.percentile(vals, 90)),
        "frac_ge_0_5": float(np.mean(vals >= 0.5)),
    }


def analyze(tokens: Sequence[str], lengths: Sequence[int], min_freq: int) -> dict:
    """Full I_MZ analysis of one token sequence under one segmentation."""
    N = int(sum(lengths))
    assert N == len(tokens), "segment lengths must cover the tokens"
    seg = segment_ids(lengths)
    vocab, mat = counts_by_word(tokens, seg, len(lengths))
    entries = imz_table(mat, vocab, lengths, N, min_freq)
    return {"summary": summarize(entries), "entries": entries, "matrix": mat, "vocab": vocab}


# --------------------------------------------------------------------------
# Null and bootstrap
# --------------------------------------------------------------------------
def permutation_null(tokens: Sequence[str], lengths: Sequence[int], min_freq: int,
                     n_perm: int, rng: np.random.Generator) -> np.ndarray:
    """Weighted-mean I_MZ under uniform token shuffles (the exact I_MZ null)."""
    toks = np.array(tokens, dtype=object)
    seg = segment_ids(lengths)
    n_seg = len(lengths)
    N = len(toks)
    out = np.empty(n_perm, dtype=np.float64)
    for r in range(n_perm):
        perm = rng.permutation(N)
        shuffled = toks[perm]
        vocab, mat = counts_by_word(shuffled, seg, n_seg)
        entries = imz_table(mat, vocab, lengths, N, min_freq)
        out[r] = summarize(entries)["weighted_mean"]
    return out


def bootstrap_ci(mat: np.ndarray, vocab: Dict[str, int], lengths: Sequence[int], N: int,
                 min_freq: int, n_boot: int, rng: np.random.Generator) -> Tuple[float, float]:
    """95% CI of the weighted mean by resampling segments with replacement.

    The word set is fixed to types with frequency >= min_freq in the original
    text; per resample the counts, H_obs, frequencies and H_rand are recomputed.
    """
    words = list(vocab.keys())
    freqs = mat.sum(axis=1)
    keep = np.where(freqs >= min_freq)[0]
    if len(keep) == 0:
        return 0.0, 0.0
    C = mat[keep]                      # (V, P)
    P = C.shape[1]
    cache: Dict[int, float] = {}
    vals = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        idx = rng.integers(0, P, size=P)
        M = C[:, idx]                  # duplicated segments count separately
        f = M.sum(axis=1)
        ok = f > 0
        if not np.any(ok):
            vals[b] = 0.0
            continue
        M = M[ok]
        f = f[ok]
        p = M / f[:, None]
        with np.errstate(divide="ignore", invalid="ignore"):
            h_obs = -np.sum(np.where(M > 0, p * np.log2(p), 0.0), axis=1)
        h_rand = np.array([cache[int(ff)] if int(ff) in cache else cache.setdefault(int(ff), h_rand_exact(int(ff), lengths, N)) for ff in f])
        vals[b] = float(np.sum((h_rand - h_obs) * f) / np.sum(f))
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi)
