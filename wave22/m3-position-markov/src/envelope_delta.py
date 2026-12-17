#!/usr/bin/env python3
"""M3: S_dep of the best permutation chains that are valid line generators.

A permutation transition matrix terminates every line only if its functional
graph reaches the terminal state from every state; with a permutation this
means a single cycle through all states (lines then have a fixed length K).
For each state space we evaluate all such cycles on the glyph-level raw MI
(cheap, exact) and simulate S_dep (R = 30) for the best one.

Not a pre-registered decision analysis: a sensitivity check of the family.
"""
from __future__ import annotations

import itertools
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
R = 30


def load_zl():
    lines = [ln for ln in corpora.load_corpus("ZL") if len(ln) >= 2]
    vocab = sorted({w for ln in lines for w in ln})
    vi = {w: i for i, w in enumerate(vocab)}
    lid = [np.array([vi[w] for w in ln], dtype=np.int64) for ln in lines]
    glyphs = [vstats.split_glyphs(w) for w in vocab]
    return lid, vocab, glyphs


def cycle_sigmas(K):
    """All K-cycles as permutations sigma (sigma[s] = successor)."""
    out = []
    for perm in itertools.permutations(range(1, K)):
        cyc = (0,) + perm
        sigma = np.empty(K, dtype=np.int64)
        for a, b in zip(cyc, cyc[1:] + cyc[:1]):
            sigma[a] = b
        out.append(sigma)
    return out


def main():
    lid, vocab, glyphs = load_zl()
    out = {}
    for name in ("S3", "S5", "S8"):
        space = m3lib.SPACES[name]
        E = m3lib.emission_matrices(space, lid, len(vocab))
        A = np.zeros((space.K, 32))
        B = np.zeros((space.K, 32))
        kl, kf = {}, {}
        for t, gs in enumerate(glyphs):
            kl.setdefault(gs[-1], len(kl)); kf.setdefault(gs[0], len(kf))
        for t, gs in enumerate(glyphs):
            A[:, kl[gs[-1]]] += E[:, t]
            B[:, kf[gs[0]]] += E[:, t]
        # evaluate every cycle on glyph-level raw MI with uniform stationarity
        # (the cycle is doubly stochastic, so pi is uniform)
        best, best_sig = -1.0, None
        for sigma in cycle_sigmas(space.K):
            J = np.zeros((32, 32))
            for s in range(space.K):
                J += (1.0 / space.K) * np.outer(A[s], B[sigma[s]])
            p1 = J.sum(1); p2 = J.sum(0); nz = J > 0
            v = float(np.sum(J[nz] * np.log2(J[nz] / np.outer(p1, p2)[nz])))
            if v > best:
                best, best_sig = v, sigma
        T = np.zeros((space.K, space.K)); T[np.arange(space.K), best_sig] = 1.0
        E_cdf = m3lib.cdf_rows(E)
        vals = []
        for r in range(R):
            rng = np.random.default_rng([SEED, 41, space.K, r, 1])
            state_lines = m3lib.generate_state_lines(space, T, len(lid), rng)
            word_lines = [m3lib.sample_words(st, E_cdf, rng) for st in state_lines]
            types = np.concatenate(word_lines)
            st = m3lib.Stats(types, word_lines, vocab, glyphs)
            prng = np.random.default_rng([SEED, 1041, space.K, r, 1])
            vals.append(st.sdep(99, prng)["delta"])
        out[name] = {"sigma": best_sig.tolist(), "line_length": space.K,
                     "glyph_raw_mi": best, "sdep_mean": float(np.mean(vals)),
                     "sdep_sd": float(np.std(vals, ddof=1)),
                     "sdep_q025": float(np.percentile(vals, 2.5)),
                     "sdep_q975": float(np.percentile(vals, 97.5)), "R": R}
        print(name, out[name], flush=True)
    with open(DATA / "envelope_delta.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
