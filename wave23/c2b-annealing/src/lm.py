"""Character n-gram language model (Witten-Bell interpolation).

Same LM as wave2/c2-solver/src/solver.py (CharLM), copied so this workstream
is self-contained; adds nothing to the C2 behaviour.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict

ALPHABET = list("abcdefghijklmnopqrstuvwxyz")
BOUND = "$"
SYMS = ALPHABET + [BOUND]
A = len(ALPHABET)
S = len(SYMS)

NEG = -1e18


class CharLM:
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
        import numpy as np
        T = np.full((S, S, A), NEG, dtype=np.float64)
        for x in range(S):
            for y in range(S):
                ctx = (SYMS[x], SYMS[y])
                for l in range(A):
                    T[x, y, l] = self.logp(ALPHABET[l], ctx)
        return T
