#!/usr/bin/env python3
"""M3 exploratory control: first-order suffix-class Markov generator.

Post hoc (not pre-registered): B8 found that ZL's word-to-word dependence is
almost entirely captured by suffix classes (class capture C = 2.66). This
control asks whether a Markov chain at the suffix-class level, with words drawn
from P(word | class), reproduces S_dep - i.e. whether the anomaly lives at the
class level rather than at position states or full word identity.

R = 100 replicates, same statistics as the main run.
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
    C = len(m3lib.SUFFIXES) + 1
    suf_index = {s: j for j, s in enumerate(m3lib.SUFFIXES + ("other",))}
    cls_of_word = np.array([suf_index[m3lib.suffix_class(w)] for w in vocab], dtype=np.int64)

    # class transition counts within lines, line-initial class counts
    T = np.zeros((C, C))
    init = np.zeros(C)
    for ln in lid:
        cs = cls_of_word[ln]
        init[cs[0]] += 1
        for a, b in zip(cs[:-1], cs[1:]):
            T[a, b] += 1
    P = (T + 0.5) / (T.sum(axis=1, keepdims=True) + 0.5 * C)
    init = (init + 0.5) / (init.sum() + 0.5 * C)
    # P(word | class)
    E = np.zeros((C, len(vocab)))
    for ln in lid:
        np.add.at(E, (cls_of_word[ln], ln), 1.0)
    for c in range(C):
        if E[c].sum() > 0:
            E[c] /= E[c].sum()
    E_cdf = m3lib.cdf_rows(E)
    T_cdf = m3lib.cdf_rows(P)
    init_cdf = np.cumsum(init)
    init_cdf[-1] = 1.0

    vals = []
    for r in range(R):
        rng = np.random.default_rng([SEED, 55, r, 1])
        wl = []
        for ln in lid:
            n = len(ln)
            cs = np.empty(n, dtype=np.int64)
            cs[0] = np.searchsorted(init_cdf, rng.random())
            for i in range(1, n):
                cs[i] = np.searchsorted(T_cdf[cs[i - 1]], rng.random())
            wl.append(m3lib.sample_words(cs, E_cdf, rng))
        types = np.concatenate(wl)
        st = m3lib.Stats(types, wl, vocab, glyphs)
        prng = np.random.default_rng([SEED, 1055, r, 1])
        vals.append(st.sdep(99, prng)["delta"])
        if (r + 1) % 25 == 0:
            print(f"{r + 1}/{R}", flush=True)
    out = {"R": R, "mean": float(np.mean(vals)), "sd": float(np.std(vals, ddof=1)),
           "q025": float(np.percentile(vals, 2.5)), "q975": float(np.percentile(vals, 97.5))}
    print(out, flush=True)
    with open(DATA / "class_markov.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
