"""Pair-matrix co-clustering.

C[p,s] ~ Multinomial over (prefix glyph p, suffix glyph s) with rate
pi[a_p] * T[b|a_p] where a_p is the letter of p and b_s the letter of s.
Maximise  sum_p rowsum(p) log pi[a_p] + sum_{p,s} C[p,s] log T[a_p, b_s]
over balanced assignments (each letter gets ~n/23 glyphs per state) by
alternating 2-opt swaps with restarts.
"""
import numpy as np
from scipy.optimize import linear_sum_assignment

class PairMatcher:
    def __init__(self, C, T, pi, letters):
        self.C = C
        self.T = np.asarray(T) + 1e-12
        self.logT = np.log(self.T)
        self.pi = np.asarray(pi) + 1e-12
        self.logpi = np.log(self.pi)
        self.L = len(letters)
        self.rs = C.sum(axis=1)
        self.cs = C.sum(axis=0)

    def capacity(self, n):
        L = self.L
        base = n // L
        rem = n - base * L
        cap = np.full(L, base)
        cap[:rem] += 1
        return cap

    def row_scores(self, b):
        # (nP, L): rowsum(p) log pi[a] + sum_s C[p,s] log T[a, b_s]
        M = np.zeros((self.C.shape[0], self.L))
        agg = np.zeros((self.L, self.C.shape[1]))
        for a in range(self.L):
            agg[a] = self.logT[a][b]
        M = self.C @ agg.T + self.rs[:, None] * self.logpi[None, :]
        return M

    def col_scores(self, a):
        M = np.zeros((self.C.shape[1], self.L))
        for bb in range(self.L):
            M[:, bb] = a_agg(a, bb, self.logT, self.C)
        return M

    def assign_exact(self, M, cap):
        """Optimal assignment with per-label capacities (expanded Hungarian)."""
        n = M.shape[0]
        cols = []
        for l in range(self.L):
            for _ in range(int(cap[l])):
                cols.append(M[:, l])
        Big = np.stack(cols, axis=1)
        r, c = linear_sum_assignment(Big, maximize=True)
        owner = np.repeat(np.arange(self.L), cap)
        assign = np.zeros(n, dtype=int)
        assign[r] = owner[c]
        return assign

    def assign_balanced(self, M, cap, fixed=None):
        """Greedy balanced assignment: repeatedly take the best (item, label)
        pair respecting capacities."""
        n, L = M.shape
        assign = np.full(n, -1)
        remaining = np.ones(n, dtype=bool)
        cap = cap.copy()
        # priority: process items in order of their best-score margin
        order = np.argsort(-(M.max(1) - np.sort(M, 1)[:, -2]))
        for it in order:
            scores = M[it].copy()
            scores[cap <= 0] = -np.inf
            best = int(np.argmax(scores))
            if not np.isfinite(scores[best]):
                # fall back: any label
                best = int(np.argmax(M[it]))
            assign[it] = best
            cap[best] -= 1
        return assign

    def objective(self, a, b):
        return float(self.rs @ self.logpi[a] + (self.C * self.logT[np.ix_(a, b)]).sum())

    def run(self, restarts=30, iters=30, seed=0, balanced=True, verbose=False):
        rng = np.random.default_rng(seed)
        nP, nS = self.C.shape
        capP = self.capacity(nP) if balanced else np.full(self.L, nP)
        capS = self.capacity(nS) if balanced else np.full(self.L, nS)
        best = (-np.inf, None, None)
        for r in range(restarts):
            # random balanced init for b
            b = np.repeat(np.arange(self.L), capS)[:nS]
            rng.shuffle(b)
            a = None
            L_prev = -np.inf
            for it in range(iters):
                M = self.row_scores(b)
                a = self.assign_exact(M, capP) if balanced else M.argmax(1)
                M = self.col_scores(a)
                b = self.assign_exact(M, capS) if balanced else M.argmax(1)
                L = self.objective(a, b)
                if L - L_prev < 1e-6:
                    break
                L_prev = L
            if L_prev > best[0]:
                best = (L_prev, a.copy(), b.copy())
            if verbose and r % 10 == 0:
                print("restart", r, "L", round(L_prev, 1), "best", round(best[0], 1))
        return best

def a_agg(a, bb, logT, C):
    out = np.zeros(C.shape[1])
    for i, aa in enumerate(a):
        out += C[i] * logT[aa, bb]
    return out
