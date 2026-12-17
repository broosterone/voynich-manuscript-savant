#!/usr/bin/env python3
"""C5: Schwartz 2026 writing-procedure generator.

Three moves per token: REUSE a word from the growing lexicon (frequency-
proportional), COPY a recent word with edits, FORGE a new word from the
letter habits estimated on ZL. See ../PRE-REGISTRATION.md.
"""
from __future__ import annotations

import numpy as np

import vstats


# --------------------------------------------------------------------------
# Letter-habit model estimated on ZL glyph lines
# --------------------------------------------------------------------------
class HabitModel:
    def __init__(self, lines):
        words = [w for line in lines for w in line]
        lens = np.array([len(w) for w in words], dtype=np.int64)
        maxlen = int(lens.max())
        self.len_p = np.bincount(lens, minlength=maxlen + 1).astype(np.float64)
        self.len_p /= self.len_p.sum()

        glyphs = sorted({g for w in words for g in w})
        self.glyphs = glyphs
        self.index = {g: i for i, g in enumerate(glyphs)}
        k = len(glyphs)

        first = np.zeros(k)
        uni = np.zeros(k)
        mid = np.zeros(k)
        end = np.zeros(k)
        trans_mid = np.zeros((k, k))
        trans_end = np.zeros((k, k))
        for w in words:
            ids = [self.index[g] for g in w]
            uni[ids[0]] += 1
            first[ids[0]] += 1
            if len(ids) == 1:
                end[ids[0]] += 1
                continue
            for a, b in zip(ids[:-2], ids[1:-1]):
                mid[b] += 1
                trans_mid[a, b] += 1
            end[ids[-1]] += 1
            trans_end[ids[-2], ids[-1]] += 1
        self.p_first = self._norm(first)
        self.p_uni = self._norm(uni)
        self.p_mid = self._norm(mid)
        self.p_end = self._norm(end)
        self.cum_first = np.cumsum(self.p_first)
        self.cum_uni = np.cumsum(self.p_uni)
        self.cum_mid = np.cumsum(self.p_mid)
        self.cum_end = np.cumsum(self.p_end)
        self.cum_trans_mid = np.cumsum(self._smooth(trans_mid), axis=1)
        self.cum_trans_end = np.cumsum(self._smooth(trans_end), axis=1)

    @staticmethod
    def _norm(v):
        s = v.sum()
        return v / s if s > 0 else np.full_like(v, 1.0 / len(v))

    @staticmethod
    def _smooth(counts, eps=0.5):
        c = counts + eps
        return c / c.sum(axis=1, keepdims=True)

    def sample_len(self, rng):
        return int(np.searchsorted(self.len_p.cumsum(), rng.random()))

    def sample_first(self, rng):
        return self.glyphs[int(np.searchsorted(self.cum_first, rng.random()))]

    def sample_uni(self, rng):
        return self.glyphs[int(np.searchsorted(self.cum_uni, rng.random()))]

    def sample_end(self, rng, prev):
        row = self.cum_trans_end[self.index[prev]]
        return self.glyphs[int(np.searchsorted(row, rng.random()))]

    def sample_mid(self, rng, prev):
        row = self.cum_trans_mid[self.index[prev]]
        return self.glyphs[int(np.searchsorted(row, rng.random()))]


# --------------------------------------------------------------------------
# Generator
# --------------------------------------------------------------------------
def forge(model, rng):
    """New word from letter habit."""
    L = model.sample_len(rng)
    if L <= 1:
        return [model.sample_uni(rng)]
    w = [model.sample_first(rng)]
    for _ in range(L - 2):
        w.append(model.sample_mid(rng, w[-1]))
    w.append(model.sample_end(rng, w[-1]))
    return w


def copy_with_edits(model, rng, src, e):
    """Copy a word and edit it: substitutions (e), insertion/deletion (e/4 each)."""
    out = list(src)
    n = len(out)
    for i in range(n):
        if rng.random() < e:
            if i == 0:
                out[i] = model.sample_first(rng)
            elif i == n - 1:
                out[i] = model.sample_end(rng, out[i - 1])
            else:
                out[i] = model.sample_mid(rng, out[i - 1])
    if rng.random() < e / 4.0:
        pos = int(rng.integers(0, len(out) + 1))
        g = model.sample_mid(rng, out[pos - 1]) if pos > 0 else model.sample_first(rng)
        out.insert(pos, g)
    if len(out) > 1 and rng.random() < e / 4.0:
        del out[int(rng.integers(0, len(out)))]
    return out


def generate(model, n_tokens, line_lengths, seed, p_reuse, p_copy, e, window=10):
    """Generate glyph lines. p_forge = 1 - p_reuse - p_copy."""
    rng = np.random.default_rng(seed)
    history = []
    words = []
    for _ in range(n_tokens):
        u = rng.random()
        if u < p_reuse and history:
            words.append(history[int(rng.integers(0, len(history)))])
        elif u < p_reuse + p_copy and history:
            j = max(0, len(history) - 1 - int(rng.integers(0, window)))
            words.append(copy_with_edits(model, rng, history[j], e))
        else:
            words.append(forge(model, rng))
        history.append(words[-1])
    lines, i = [], 0
    for L in line_lengths:
        lines.append(words[i:i + L])
        i += L
    return lines
