#!/usr/bin/env python3
"""M3 post-hoc ladder variants: word-bigram Markov at two mixture weights.

The pre-registered LAD-1 uses B6's 0.8 bigram + 0.2 unigram backoff. Q58's
message-free word-bigram (B3) reached F4 0.179, so the dilution by the unigram
component matters. Here the same generator is run with p_bigram = 1.0 (pure
empirical bigram rows) and 0.8 (the pre-registered version), R = 100.

Post hoc, not part of the pre-registered decision.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import corpora  # noqa: E402
import m3lib  # noqa: E402
import vstats  # noqa: E402

SEED = m3lib.SEED
DATA = HERE.parent / "data"
R = 100


def main():
    lines = [ln for ln in corpora.load_corpus("ZL") if len(ln) >= 2]
    vocab = sorted({w for ln in lines for w in ln})
    vi = {w: i for i, w in enumerate(vocab)}
    lid = [np.array([vi[w] for w in ln], dtype=np.int64) for ln in lines]
    glyphs = [vstats.split_glyphs(w) for w in vocab]
    V = len(vocab)
    uni = np.bincount(np.concatenate(lid), minlength=V).astype(np.float64)
    uni /= uni.sum()
    uni_cdf = np.cumsum(uni)
    uni_cdf[-1] = 1.0
    init = np.bincount(np.array([ln[0] for ln in lid]), minlength=V).astype(np.float64)
    init /= init.sum()
    init_cdf = np.cumsum(init)
    init_cdf[-1] = 1.0
    rows = {}
    for ln in lid:
        for a, b in zip(ln[:-1], ln[1:]):
            rows.setdefault(int(a), []).append(int(b))
    row_t = {}
    for a, bs in rows.items():
        c = np.bincount(bs, minlength=V).astype(np.float64)
        c /= c.sum()
        row_t[a] = (np.nonzero(c)[0], np.cumsum(c[c > 0]))

    out = {}
    for p_big in (1.0, 0.8):
        vals = []
        for r in range(R):
            rng = np.random.default_rng([SEED, 88, int(p_big * 10), r, 1])
            wl = []
            for ln in lid:
                n = len(ln)
                w = np.empty(n, dtype=np.int64)
                w[0] = np.searchsorted(init_cdf, rng.random())
                for i in range(1, n):
                    prev = int(w[i - 1])
                    if prev in row_t and rng.random() < p_big:
                        tg, cd = row_t[prev]
                        w[i] = tg[np.searchsorted(cd, rng.random() * cd[-1])]
                    else:
                        w[i] = np.searchsorted(uni_cdf, rng.random())
                wl.append(w)
            st = m3lib.Stats(np.concatenate(wl), wl, vocab, glyphs)
            prng = np.random.default_rng([SEED, 1088, int(p_big * 10), r, 1])
            vals.append(st.sdep(99, prng)["delta"])
        out[f"p_bigram_{p_big:.1f}"] = {
            "R": R, "mean": float(np.mean(vals)), "sd": float(np.std(vals, ddof=1)),
            "q025": float(np.percentile(vals, 2.5)), "q975": float(np.percentile(vals, 97.5))}
        print(f"p_bigram {p_big}: {out[f'p_bigram_{p_big:.1f}']}", flush=True)
    with open(DATA / "ladder_variants.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
