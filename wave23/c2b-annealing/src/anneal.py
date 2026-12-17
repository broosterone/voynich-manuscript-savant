"""Simulated annealing (heat-bath Gibbs) over the hard atom-to-letter key.

Objective: trigram log-likelihood of the decoded letter stream (the same
Witten-Bell LM as C2, restricted to order 3 for speed during search; the
order-5 score ranks restarts at the end).

Moves:
  * single-atom heat-bath update  (exact incremental delta, O(occurrences))
  * block move: swap the letter values of two whole homophone groups
    (Metropolis on the exact full score).

The temperature is geometric from t0 to t1 over the annealed sweeps, then a
few greedy sweeps.  Per-atom deltas are divided by max(1, occurrences) so
that frequent and rare atoms are explored on a comparable scale.
"""
from __future__ import annotations

import numpy as np

BOUND = 26


class Annealer:
    def __init__(self, corpus, T, key_init, seed=0, counts=None, mode="lm"):
        self.corpus = corpus
        self.T = T                       # (27, 27, 26) trigram log-probs
        self.rng = np.random.default_rng(seed)
        self.key = np.asarray(key_init, dtype=np.int8).copy()
        self.letters, self.owner = corpus.letter_stream(self.key)
        V = len(corpus.vocab)
        self.pos = [np.where(self.owner == a)[0] for a in range(V)]
        self.N = len(self.letters)
        self.mode = mode
        self._term_cache = {}
        self.counts = None
        if mode == "gen":
            self.counts = np.asarray(counts, dtype=np.float64)
            self.n_letter = np.zeros(26)
            np.add.at(self.n_letter, self.key, self.counts)
            self.emit_const = float(np.sum(
                np.where(self.counts > 0, self.counts * np.log(np.maximum(self.counts, 1e-300)), 0.0)))

    # ------------------------------------------------------------------
    def full_score(self):
        T, L, N = self.T, self.letters, self.N
        if N == 0:
            return 0.0
        s = T[BOUND, BOUND, L[0]]
        if N >= 2:
            s += T[BOUND, L[0], L[1]]
        if N >= 3:
            s += T[L[:-2], L[1:-1], L[2:]].sum()
        return float(s)

    def emission_score(self):
        nl = self.n_letter
        tot = self.emit_const - float(np.sum(
            np.where(nl > 0, nl * np.log(np.maximum(nl, 1e-300)), 0.0)))
        return tot

    def gen_score(self):
        return self.emission_score() + self.full_score()

    def emission_delta_all(self, a):
        """Delta of the emission term for atom a -> each letter (vector, 26).

        E = const - sum_l n_l log n_l, so moving n_a from x to y gives
        dE(y) = A(y) - A(x) + B(x), with A(t) = -(n_t+n_a)log(n_t+n_a) + n_t log n_t
        and B(x) = -(n_x-n_a)log(n_x-n_a) + n_x log n_x; dE(x) = 0.
        """
        n_a = self.counts[a]
        nl = self.n_letter
        x = int(self.key[a])
        d = np.zeros(26)
        if n_a <= 0:
            return d
        def t(m):
            m = np.asarray(m, dtype=np.float64)
            return np.where(m > 0, m * np.log(np.maximum(m, 1e-300)), 0.0)
        A = -t(nl + n_a) + t(nl)
        B = -t(nl[x] - n_a) + t(nl[x])
        d = A + B
        d[x] = 0.0
        return d

    def decoded(self):
        return self.letters

    # ------------------------------------------------------------------
    def delta_all_letters(self, a):
        """Exact delta of assigning atom a each of the 26 letters.

        Batch formulation: every affected trigram term (index p, p+1 or p+2
        for an occurrence p) is recomputed with all occurrences of a set to
        the candidate letter, which stays exact when occurrences are adjacent
        (overlapping terms).
        """
        T, L, N = self.T, self.letters, self.N
        P = self.pos[a]
        if P.size == 0:
            return np.zeros(26)
        cached = self._term_cache.get(a)
        if cached is None:
            idx = np.unique(np.concatenate([P, P + 1, P + 2]))
            idx = idx[idx < N]
            m0 = np.isin(idx - 2, P)
            m1 = np.isin(idx - 1, P)
            m2 = np.isin(idx, P)
            cached = (idx, m0, m1, m2)
            self._term_cache[a] = cached
        idx, m0, m1, m2 = cached
        l0 = np.where(idx >= 2, L[np.maximum(idx - 2, 0)], BOUND)
        l1 = np.where(idx >= 1, L[np.maximum(idx - 1, 0)], BOUND)
        l2 = L[idx]
        old = float(T[l0, l1, l2].sum())
        ys = np.arange(26, dtype=np.int64)[:, None]
        c0 = np.where(m0[None, :], ys, l0[None, :])
        c1 = np.where(m1[None, :], ys, l1[None, :])
        c2 = np.where(m2[None, :], ys, l2[None, :])
        new = T[c0, c1, c2].sum(axis=1)
        return new - old

    def gibbs_atom(self, a, temp, scale=True):
        delta = self.delta_all_letters(a)
        if self.mode == "gen":
            delta = delta + self.emission_delta_all(a)
        if temp <= 1e-12:
            y = int(np.argmax(delta))
        else:
            d = delta / (max(1, self.pos[a].size) if scale else 1.0)
            z = d / temp
            z -= z.max()
            p = np.exp(z)
            p /= p.sum()
            y = int(self.rng.choice(26, p=p))
        if y != self.key[a]:
            self.letters[self.pos[a]] = y
            if self.mode == "gen":
                self.n_letter[self.key[a]] -= self.counts[a]
                self.n_letter[y] += self.counts[a]
            self.key[a] = y
        return y

    def swap_groups(self, l1, l2, temp):
        """Metropolis swap of the letter values of all atoms of l1 and l2."""
        if l1 == l2:
            return False
        a1 = np.where(self.key == l1)[0]
        a2 = np.where(self.key == l2)[0]
        if a1.size + a2.size == 0:
            return False
        score = self.gen_score if self.mode == "gen" else self.full_score
        before = score()
        self.letters[self.pos_concat(a1)] = l2
        self.letters[self.pos_concat(a2)] = l1
        self.key[a1] = l2
        self.key[a2] = l1
        if self.mode == "gen":
            self.n_letter = np.zeros(26)
            np.add.at(self.n_letter, self.key, self.counts)
        after = score()
        if temp <= 1e-12:
            accept = after >= before
        else:
            accept = self.rng.random() < np.exp(min(0.0, (after - before) / temp))
        if not accept:
            self.letters[self.pos_concat(a1)] = l1
            self.letters[self.pos_concat(a2)] = l2
            self.key[a1] = l1
            self.key[a2] = l2
            if self.mode == "gen":
                self.n_letter = np.zeros(26)
                np.add.at(self.n_letter, self.key, self.counts)
        return accept

    def pos_concat(self, atoms):
        if len(atoms) == 0:
            return np.array([], dtype=np.int64)
        return np.concatenate([self.pos[a] for a in atoms])

    # ------------------------------------------------------------------
    def sweep(self, temp, scale=True):
        order = self.rng.permutation(len(self.corpus.vocab))
        for a in order:
            self.gibbs_atom(int(a), temp, scale=scale)

    def anneal(self, sweeps=100, t0=2.0, t1=0.02, greedy_sweeps=10, block_moves=2.0,
               scale=False):
        """Run the schedule. block_moves = expected number of swap proposals per sweep.

        scale=True divides each atom's delta by its occurrence count; dev runs
        show that this destroys the search signal, so the default is False.
        """
        if sweeps > 1:
            temps = t0 * (t1 / t0) ** (np.arange(sweeps) / (sweeps - 1))
        else:
            temps = np.array([t1])
        for s, temp in enumerate(temps):
            self.sweep(float(temp), scale=scale)
            if block_moves > 0:
                n_sw = self.rng.poisson(block_moves)
                for _ in range(n_sw):
                    l1, l2 = self.rng.integers(0, 26, size=2)
                    self.swap_groups(int(l1), int(l2), float(temp))
        for _ in range(greedy_sweeps):
            self.sweep(1e-9, scale=scale)
        return self
