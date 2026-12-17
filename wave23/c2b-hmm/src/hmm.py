"""Bigram-HMM solver for Naibbe-style homophonic ciphers.

Latent chain: plaintext letters. Transition: Latin bigram P(b|a).
Observation: token = 1 glyph (unigram) or 2 glyphs (prefix, suffix); each
glyph has a letter-dependent emission potential theta_state[glyph][letter].
Segmentation alternatives are marginalised exactly in forward-backward.
EM updates theta; annealing sharpens it over rounds.
"""
import math
import numpy as np

class HMMSolver:
    def __init__(self, lines, alt_lines, T, pi, letters, topk=8, prior=0.5):
        self.lines = lines
        self.T = np.asarray(T, dtype=float)
        self.pi = np.asarray(pi, dtype=float)
        self.letters = letters
        self.n = len(letters)
        self.Tlog = np.log(self.T + 1e-300)
        self.pilog = np.log(self.pi + 1e-300)
        self.segs = []
        for line in alt_lines:
            line_segs = []
            for alts in line:
                alts = sorted(alts, key=lambda x: -x[1])[:topk]
                line_segs.append([(tuple(seg), math.exp(lp)) for seg, lp in alts])
            self.segs.append(line_segs)
        self.pieces = {"U": set(), "P": set(), "S": set()}
        for line_segs in self.segs:
            for alts in line_segs:
                for seg, _ in alts:
                    if len(seg) == 1:
                        self.pieces["U"].add(seg[0])
                    else:
                        self.pieces["P"].add(seg[0]); self.pieces["S"].add(seg[1])
        self.index = {st: {g: i for i, g in enumerate(sorted(self.pieces[st]))} for st in "UPS"}
        self.theta = {}
        for st in "UPS":
            k = len(self.pieces[st]) or 1
            self.theta[st] = np.full((k, self.n), 1.0 / self.n)
        self.prior = prior

    def init_frequency(self, uni, pre, suf):
        """Rank-match glyph frequencies to Latin unigram, 6 homophones/letter."""
        for st, counts in (("U", uni), ("P", pre), ("S", suf)):
            idx = self.index[st]
            order = sorted(idx, key=lambda g: -counts.get(g, 0))
            lat = sorted(range(self.n), key=lambda a: -self.pi[a])
            arr = np.zeros((len(idx), self.n))
            for j, g in enumerate(order):
                a = lat[min(j // 6, self.n - 1)]
                arr[idx[g], a] = 1.0
            self.theta[st] = (arr + 0.02) / (arr + 0.02).sum(axis=1, keepdims=True)

    def init_random(self, rng, sharp=3.0):
        for st in "UPS":
            k = self.theta[st].shape[0]
            arr = rng.random((k, self.n)) ** sharp
            self.theta[st] = arr / arr.sum(axis=1, keepdims=True)

    def estep(self, accumulate=True, collect=False):
        n, T = self.n, self.T
        cnt = {"U": np.zeros_like(self.theta["U"]), "P": np.zeros_like(self.theta["P"]), "S": np.zeros_like(self.theta["S"])}
        loglik = 0.0
        marginals = []
        for line_segs in self.segs:
            K = len(line_segs)
            if K == 0:
                continue
            # forward
            F = [None] * K
            for k, alts in enumerate(line_segs):
                vec = np.zeros(n)
                for seg, w in alts:
                    if len(seg) == 1:
                        th = self.theta["U"][self.index["U"][seg[0]]]
                        vec += w * ((self.pi if k == 0 else F[k-1] @ T) * th)
                    else:
                        th1 = self.theta["P"][self.index["P"][seg[0]]]
                        th2 = self.theta["S"][self.index["S"][seg[1]]]
                        a = (self.pi if k == 0 else F[k-1] @ T) * th1
                        vec += w * ((a @ T) * th2)
                F[k] = vec
            Z = F[K-1].sum()
            if Z <= 0 or not np.isfinite(Z):
                continue
            loglik += math.log(Z)
            # backward
            B = [None] * K
            B[K-1] = np.ones(n)
            for k in range(K-2, -1, -1):
                vec = np.zeros(n)
                for seg, w in line_segs[k+1]:
                    if len(seg) == 1:
                        th = self.theta["U"][self.index["U"][seg[0]]]
                        vec += w * (T @ (th * B[k+1]))
                    else:
                        th1 = self.theta["P"][self.index["P"][seg[0]]]
                        th2 = self.theta["S"][self.index["S"][seg[1]]]
                        bb = ((th2 * B[k+1]) @ T.T) * th1
                        vec += w * (T @ bb)
                B[k] = vec
            if collect:
                line_marg = []
                for k, alts in enumerate(line_segs):
                    prev = self.pi if k == 0 else F[k-1]
                    alt_post = []
                    for seg, w in alts:
                        if len(seg) == 1:
                            th = self.theta["U"][self.index["U"][seg[0]]]
                            g = (prev * th) * B[k] if k == 0 else ((prev @ T) * th) * B[k]
                            alt_post.append(((seg, w), float(g.sum() / Z), g / Z))
                        else:
                            th1 = self.theta["P"][self.index["P"][seg[0]]]
                            th2 = self.theta["S"][self.index["S"][seg[1]]]
                            a = (prev * th1) if k == 0 else ((prev @ T) * th1)
                            M = w * a[:, None] * T * th2[None, :] * B[k][None, :] / Z
                            alt_post.append(((seg, w), M.sum() , (M.sum(axis=1), M.sum(axis=0))))
                    line_marg.append(alt_post)
                marginals.append(line_marg)
                continue
            if not accumulate:
                continue
            for k, alts in enumerate(line_segs):
                prev = self.pi if k == 0 else F[k-1]
                for seg, w in alts:
                    if len(seg) == 1:
                        th = self.theta["U"][self.index["U"][seg[0]]]
                        g = ((prev * th) * B[k]) if k == 0 else (((prev @ T) * th) * B[k])
                        cnt["U"][self.index["U"][seg[0]]] += g / Z
                    else:
                        th1 = self.theta["P"][self.index["P"][seg[0]]]
                        th2 = self.theta["S"][self.index["S"][seg[1]]]
                        a = (prev * th1) if k == 0 else ((prev @ T) * th1)
                        M = w * a[:, None] * T * th2[None, :] * B[k][None, :] / Z
                        cnt["P"][self.index["P"][seg[0]]] += M.sum(axis=1)
                        cnt["S"][self.index["S"][seg[1]]] += M.sum(axis=0)
        if collect:
            return loglik, marginals
        return loglik, cnt

    def mstep(self, cnt, beta=1.0):
        for st in "UPS":
            arr = cnt[st] + self.prior
            if beta != 1.0:
                arr = arr ** beta
            self.theta[st] = arr / arr.sum(axis=1, keepdims=True)

    def run(self, rounds=20, beta0=0.5, beta1=4.0, verbose=False):
        hist = []
        for r in range(rounds):
            beta = beta0 + (beta1 - beta0) * r / max(1, rounds - 1)
            ll, cnt = self.estep()
            self.mstep(cnt, beta=beta)
            hist.append(ll)
            if verbose:
                print("  round", r, "ll", round(ll, 1), "beta", round(beta, 2))
        return hist

    def decode(self):
        """Posterior decoding: per token, best alternative and best letter(s)."""
        _, marginals = self.estep(collect=True)
        out = []
        for line_marg in marginals:
            letters_line = []
            for alt_post in line_marg:
                best = max(alt_post, key=lambda x: x[1])
                (seg, _), post, marg = best
                if len(seg) == 1:
                    letters_line.append(self.letters[int(np.argmax(marg))])
                else:
                    bm, cm = marg
                    letters_line.append(self.letters[int(np.argmax(bm))] + self.letters[int(np.argmax(cm))])
            out.append(letters_line)
        return out
