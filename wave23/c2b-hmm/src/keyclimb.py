"""Annealed hill-climbing over the glyph->letter key.

Fixed segmentation (Viterbi from the lexicon). The plaintext letter stream
is the concatenation of the letters of every token; the score is the
character n-gram log-likelihood of that stream (line boundaries reset the
context). Moves change one key entry (state, glyph) -> letter; the delta is
computed only over the positions containing that glyph.
"""
import math
import numpy as np

class KeyClimber:
    def __init__(self, lines_pieces, lm, letters, order=3, dir_alpha=0.0, pi=None, chi2_weight=0.0):
        self.chi2_weight = chi2_weight
        # dir_alpha > 0 adds a Dirichlet-multinomial prior on decoded letter
        # counts with mean pi (prevents degenerate keys that game the LM).
        self.dir_alpha = dir_alpha
        self.prior_pi = None
        if dir_alpha > 0 and pi is not None:
            self.prior_pi = np.asarray(pi, dtype=float)
            self.prior_pi = self.prior_pi / self.prior_pi.sum()
        # lines_pieces: list of lines; each line is a list of tokens; each token
        # is a tuple of pieces; piece -> state by position
        self.lm = lm
        self.letters = letters
        self.n = len(letters)
        self.order = order
        self.lines = []
        key_index = {}
        keys = []
        for line in lines_pieces:
            positions = []
            for tok in line:
                for j, g in enumerate(tok):
                    st = "U" if len(tok) == 1 else ("P" if j == 0 else "S")
                    k = (st, g)
                    if k not in key_index:
                        key_index[k] = len(keys)
                        keys.append(k)
                    positions.append(key_index[k])
            self.lines.append(positions)
        self.keys = keys
        self.nkeys = len(keys)
        self.key = np.zeros(self.nkeys, dtype=int)
        # precompute for each position the trigram contexts it participates in
        # a trigram (p0,p1,p2) is scored as logp(letter[p2] | ctx of p0,p1)
        self.tri = []   # per line: list of (i0,i1,i2)
        for positions in self.lines:
            L = len(positions)
            line_tri = []
            for i in range(1, L):
                ctx = ""
                for j in range(max(0, i - (order - 1)), i):
                    ctx += "?"  # placeholder: contexts are letters, resolved at scoring
                line_tri.append(i)
            self.tri.append(line_tri)
        # positions per key
        self.pos_of_key = [[] for _ in range(self.nkeys)]
        for li, positions in enumerate(self.lines):
            for i, k in enumerate(positions):
                self.pos_of_key[k].append((li, i))
        self.letters_lines = [[self.letters[0]] * len(p) for p in self.lines]
        self.counts = np.zeros(self.n)
        self.target = None
        if chi2_weight > 0 and pi is not None:
            tot = sum(len(p) for p in self.lines)
            pp = np.asarray(pi, dtype=float); pp = pp / pp.sum()
            self.target = tot * pp
        if self.prior_pi is not None:
            self.logA = np.log(self.dir_alpha * self.prior_pi + 1e-9)
        else:
            self.logA = None

    def letters_of(self, li):
        return self.letters_lines[li]

    def score_line(self, li):
        s = 0.0
        letters = self.letters_lines[li]
        ctx = ""
        for ch in letters:
            s += self.lm.logp(ch, ctx)
            ctx = (ctx + ch)[-(self.order - 1):]
        return s

    def total_score(self):
        return sum(self.score_line(li) for li in range(len(self.lines)))

    def prior_total(self):
        out = 0.0
        if self.target is not None:
            out += -0.5 * self.chi2_weight * float((((self.counts - self.target) ** 2) / self.target).sum())
        if self.prior_pi is None:
            return out
        from math import lgamma
        a = self.dir_alpha * self.prior_pi
        return out + float(sum(lgamma(a[i] + self.counts[i]) - lgamma(a[i]) for i in range(self.n)) - lgamma(self.dir_alpha + self.counts.sum()) + lgamma(self.dir_alpha))

    def window_delta(self, li, i, new_letter):
        """Score change if the letter at position i changes to new_letter."""
        letters = self.letters_lines[li]
        old = letters[i]
        if old == new_letter:
            return 0.0
        L = len(letters)
        lo = max(0, i - (self.order - 1))
        hi = min(L - 1, i + (self.order - 1))
        def sc(ls):
            s = 0.0
            for j in range(max(1, lo), hi + 1):
                ctx = "".join(ls[max(0, j - (self.order - 1)):j])
                s += self.lm.logp(ls[j], ctx)
            return s
        before = sc(letters)
        letters[i] = new_letter
        after = sc(letters)
        letters[i] = old
        return after - before

    def move_delta(self, k, new_letter):
        """Exact score change if every occurrence of key k becomes new_letter."""
        d = 0.0
        by_line = {}
        for li, i in self.pos_of_key[k]:
            by_line.setdefault(li, []).append(i)
        for li, idxs in by_line.items():
            letters = self.letters_lines[li]
            idxs = sorted(idxs)
            clusters = [[idxs[0]]]
            for i in idxs[1:]:
                if i - clusters[-1][-1] > self.order:
                    clusters.append([i])
                else:
                    clusters[-1].append(i)
            for cl in clusters:
                lo = max(0, cl[0] - (self.order - 1))
                hi = min(len(letters) - 1, cl[-1] + (self.order - 1))
                def sc(ls):
                    s = 0.0
                    for j in range(max(1, lo), hi + 1):
                        ctx = "".join(ls[max(0, j - (self.order - 1)):j])
                        s += self.lm.logp(ls[j], ctx)
                    return s
                before = sc(letters)
                saved = [letters[i] for i in cl]
                for i in cl:
                    letters[i] = new_letter
                after = sc(letters)
                for i, v in zip(cl, saved):
                    letters[i] = v
                d += after - before
        return d

    def refresh(self):
        self.counts[:] = 0
        for line in self.lines:
            for k in line:
                self.counts[self.key[k]] += 1
        for li, positions in enumerate(self.lines):
            for i, k in enumerate(positions):
                self.letters_lines[li][i] = self.letters[self.key[k]]

    def prior_delta(self, old, new):
        d = 0.0
        if self.logA is not None:
            n = self.counts
            d += float(np.log(n[new] + np.exp(self.logA[new])) - np.log(n[old] + np.exp(self.logA[old])))
        if self.target is not None:
            t = self.target
            n = self.counts
            # -0.5 * chi2 with +1 to new, -1 to old
            d += -0.5 * self.chi2_weight * (((n[new] + 1 - t[new]) ** 2 - (n[new] - t[new]) ** 2) / t[new]
                                           + ((n[old] - 1 - t[old]) ** 2 - (n[old] - t[old]) ** 2) / t[old])
        return d

    def apply(self, k, new):
        old = self.key[k]
        self.key[k] = new
        for li, i in self.pos_of_key[k]:
            self.letters_lines[li][i] = self.letters[new]
            self.counts[int(old)] -= 1
            self.counts[new] += 1

    def gibbs(self, rng, sweeps=60, T0=5.0, T1=0.5, verbose=False):
        cur = self.total_score() + self.prior_total()
        best = cur
        bestkey = self.key.copy()
        for sw in range(sweeps):
            T = T0 * (T1 / T0) ** (sw / max(1, sweeps - 1))
            for k in rng.permutation(self.nkeys):
                old = int(self.key[k])
                deltas = np.empty(self.n)
                for a in range(self.n):
                    if a == old:
                        deltas[a] = 0.0
                    else:
                        deltas[a] = self.move_delta(k, self.letters[a]) + self.prior_delta(old, a)
                p = np.exp((deltas - deltas.max()) / T)
                p /= p.sum()
                new = int(rng.choice(self.n, p=p))
                if new != old:
                    self.apply(k, new)
                    cur += deltas[new]
                    if cur > best:
                        best = cur
                        bestkey = self.key.copy()
            if verbose and sw % 10 == 0:
                print("gibbs sweep", sw, "T", round(T, 2), "cur", round(cur, 1), "best", round(best, 1))
        self.key = bestkey
        self.refresh()
        return best

    def climb(self, rng, sweeps=60, T0=2.0, T1=0.05, swap_frac=0.5, verbose=False):
        cur = self.total_score()
        best = cur
        bestkey = self.key.copy()
        for sw in range(sweeps):
            T = T0 * (T1 / T0) ** (sw / max(1, sweeps - 1))
            order = rng.permutation(self.nkeys)
            for k in order:
                if rng.random() < swap_frac:
                    k2 = int(rng.integers(self.nkeys))
                    if k2 == k or self.key[k2] == self.key[k]:
                        continue
                    d = self.move_delta(k, self.letters[self.key[k2]]) + self.move_delta(k2, self.letters[self.key[k]])
                    d += self.prior_delta(self.key[k], self.key[k2]) + self.prior_delta(self.key[k2], self.key[k])
                    if d >= 0 or rng.random() < math.exp(min(0.0, d / T)):
                        a, b = self.key[k], self.key[k2]
                        self.apply(k, b); self.apply(k2, a)
                        cur += d
                        if cur > best:
                            best = cur
                            bestkey = self.key.copy()
                else:
                    new = int(rng.integers(self.n))
                    if new == self.key[k]:
                        continue
                    d = self.move_delta(k, self.letters[new]) + self.prior_delta(self.key[k], new)
                    if d >= 0 or rng.random() < math.exp(min(0.0, d / T)):
                        self.apply(k, new)
                        cur += d
                        if cur > best:
                            best = cur
                            bestkey = self.key.copy()
            # exact recomputation guards against drift of the incremental score
            cur = self.total_score() + self.prior_total()
            if cur > best:
                best = cur
                bestkey = self.key.copy()
            if verbose and sw % 10 == 0:
                print("sweep", sw, "T", round(T, 3), "cur", round(cur, 1), "best", round(best, 1))
        self.key = bestkey
        self.refresh()
        return best
