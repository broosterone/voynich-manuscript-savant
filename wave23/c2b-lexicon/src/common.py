"""Shared helpers for C2b lexicon-crib solver.

CharLM, evaluate() and token_accuracy() are copied verbatim (or nearly) from
the C2 solver (wave2/c2-solver/src/solver.py, this project) so the held-out
metrics are directly comparable. Credit: Voynich assault C2 workstream.
"""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ALPHABET = list("abcdefghijklmnopqrstuvwxyz")
BOUND = "$"
SYMS = ALPHABET + [BOUND]
A = len(ALPHABET)
S = len(SYMS)


class CharLM:
    """Witten-Bell interpolated character n-gram LM (from C2 solver.py)."""

    def __init__(self, order=5):
        self.order = order
        self.counts = defaultdict(Counter)
        self.totals = defaultdict(int)
        self.types = defaultdict(int)
        self.uni = Counter()
        self.uni_total = 0

    def train(self, lines):
        for line in lines:
            letters = [c for c in line.lower() if "a" <= c <= "z"]
            seq = [BOUND] * (self.order - 1) + letters
            for i in range(self.order - 1, len(seq)):
                ctx = tuple(seq[i - self.order + 1:i])
                ch = seq[i]
                self.counts[ctx][ch] += 1
                self.totals[ctx] += 1
                self.uni[ch] += 1
                self.uni_total += 1
        for ctx, c in self.counts.items():
            self.types[ctx] = len(c)

    def prob(self, ch, ctx):
        if not ctx:
            return (self.uni.get(ch, 0) + 0.01) / (self.uni_total + 0.01 * A)
        c = self.counts.get(ctx)
        if not c:
            return self.prob(ch, ctx[1:])
        n = self.totals[ctx]
        t = self.types[ctx]
        return (c.get(ch, 0) + t * self.prob(ch, ctx[1:])) / (n + t)

    def logp(self, ch, ctx):
        return math.log(self.prob(ch, ctx))

    def score(self, letters):
        seq = [BOUND] * (self.order - 1) + list(letters)
        total = 0.0
        for i in range(self.order - 1, len(seq)):
            total += self.logp(seq[i], tuple(seq[i - self.order + 1:i]))
        return total

    def trigram_tensor(self):
        """T[x, y, l] = log P(l | (x, y)) for all 27x27x27 symbol triples (from C2)."""
        import numpy as np
        NEG = -1e18
        T = np.full((S, S, A), NEG, dtype=np.float64)
        for x in range(S):
            for y in range(S):
                ctx = (SYMS[x], SYMS[y])
                for l in range(A):
                    T[x, y, l] = self.logp(ALPHABET[l], ctx)
        return T

    def bigram_matrix(self):
        """B[y, l] = log P(l | y) (from C2)."""
        import numpy as np
        NEG = -1e18
        B = np.full((S, A), NEG, dtype=np.float64)
        for y in range(S):
            for l in range(A):
                B[y, l] = self.logp(ALPHABET[l], (SYMS[y],))
        return B


def levenshtein_counts(a, b):
    """(matches, subs, ins, dels) under an optimal alignment (from C2)."""
    n, m = len(a), len(b)
    INF = 10 ** 9
    dp = [[INF] * (m + 1) for _ in range(n + 1)]
    op = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            d = dp[i][j]
            if d >= INF:
                continue
            if i < n and j < m:
                cost = 0 if a[i] == b[j] else 1
                if d + cost < dp[i + 1][j + 1]:
                    dp[i + 1][j + 1] = d + cost
                    op[i + 1][j + 1] = ("match" if cost == 0 else "sub", i, j)
            if i < n and d + 1 < dp[i + 1][j]:
                dp[i + 1][j] = d + 1
                op[i + 1][j] = ("del", i, j)
            if j < m and d + 1 < dp[i][j + 1]:
                dp[i][j + 1] = d + 1
                op[i][j + 1] = ("ins", i, j)
    matches = subs = ins = dels = 0
    i, j = n, m
    while (i, j) != (0, 0):
        o, pi, pj = op[i][j]
        if o == "match":
            matches += 1
        elif o == "sub":
            subs += 1
        elif o == "del":
            dels += 1
        else:
            ins += 1
        i, j = pi, pj
    return matches, subs, ins, dels


def evaluate(decoded_lines, truth_lines):
    """Character accuracy by per-line optimal alignment (from C2).
    decoded_lines may be strings or lists of letter indices.
    """
    total_truth = total_match = total_sub = total_ins = total_del = 0
    for dec, truth in zip(decoded_lines, truth_lines):
        if not isinstance(dec, str):
            dec = ''.join(ALPHABET[x] for x in dec)
        m, s, i, d = levenshtein_counts(dec, truth)
        total_match += m
        total_sub += s
        total_ins += i
        total_del += d
        total_truth += len(truth)
    return {
        "char_accuracy": total_match / max(1, total_truth),
        "substitutions": total_sub,
        "insertions": total_ins,
        "deletions": total_del,
        "truth_letters": total_truth,
        "matched": total_match,
    }


def token_accuracy(token_letters, truth_tokens):
    ok = n = 0
    for dec, truth in zip(token_letters, truth_tokens):
        ok += int(dec == truth)
        n += 1
    return ok / max(1, n)


def load_tokens(path):
    return [line.split() for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def load_truth(path):
    return [line.strip() for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def load_truth_tokens(path):
    tt = json.loads(Path(path).read_text())
    return [x for line in tt for x in line]
