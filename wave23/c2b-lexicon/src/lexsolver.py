"""Lexicon-crib EM solver for the Naibbe control.

Model (token-level key)
------------------------
Every ciphertext token is 1 or 2 plaintext letters (a property of the
Naibbe token structure, not of the truth).  The key q(t -> s) maps each
token *type* t to a distribution over the 702 strings s of length 1-2.
The plaintext is a sequence of words: each word is either a crib-lexicon
word (a common Latin word form) or an unknown chunk handled letter by
letter by a character LM.  The observed token boundaries chunk each
word into 1-2 letter pieces, each emitted by q.

EM: E-step = Viterbi over (token position x LM bigram state) with word
transitions; M-step = expected counts renormalise q (Dirichlet prior from
Latin letter statistics).  Restarts are ranked by the 5-gram LM score of
the decoded text, exactly like C2.
"""
from __future__ import annotations

import math
import random
from collections import Counter

import numpy as np

from common import ALPHABET, A, CharLM

NEG = -1e18

# chunk index: 0..25 one-letter, 26 + c1*26 + c2 two-letter
CHUNK_C1 = np.array([ord(c) - 97 for c in ALPHABET] + [i for i in range(26) for _ in range(26)])
CHUNK_C2 = np.array([-1] * 26 + [j for _ in range(26) for j in range(26)])
NC = 702


def chunk_str(k: int) -> str:
    if k < 26:
        return ALPHABET[k]
    k -= 26
    return ALPHABET[k // 26] + ALPHABET[k % 26]


class LexSolver:
    def __init__(self, tokens_by_line, lm, lexicon, seed=0, length_prior=0.5):
        self.tokens_by_line = tokens_by_line
        self.lm = lm
        self.lexicon = lexicon          # list of word strings
        self.seed = seed
        self.length_prior = length_prior
        flat = [t for line in tokens_by_line for t in line]
        self.types = sorted(set(flat))
        self.type_id = {t: i for i, t in enumerate(self.types)}
        self.tok_ids = [[self.type_id[t] for t in line] for line in tokens_by_line]
        self.V = len(self.types)
        self.freq = Counter(flat)
        # Latin chunk prior
        uni = np.array([lm.uni.get(c, 0) + 0.01 for c in ALPHABET])
        uni /= uni.sum()
        bi = np.zeros((26, 26))
        for c1 in ALPHABET:
            ctx = (c1,)
            row = np.array([lm.prob(c2, ctx) for c2 in ALPHABET])
            bi[ALPHABET.index(c1)] = row / row.sum()
        prior = np.zeros(NC)
        prior[:26] = (1 - length_prior) * uni
        prior[26:] = length_prior * bi.reshape(-1)
        self.prior = prior / prior.sum()
        # bigram LM tables for the DP (state = last letter, 26 = boundary)
        self.lm1 = np.zeros((27, 26))
        for u in range(27):
            ctx = () if u == 26 else (ALPHABET[u],)
            for c in range(26):
                self.lm1[u, c] = lm.logp(ALPHABET[c], ctx)
        self.lm2 = np.zeros((26, 26))
        for c1 in range(26):
            for c2 in range(26):
                self.lm2[c1, c2] = lm.logp(ALPHABET[c2], (ALPHABET[c1],))
        # lexicon data
        tot = sum(sum(lm.uni.get(c, 0) for c in w) + 1.0 for w in lexicon)
        self.lex = []
        for w in lexicon:
            mass = sum(lm.uni.get(c, 0) for c in w) + 1.0
            self.lex.append({
                'w': w, 'L': len(w),
                'logp': math.log(mass / tot),
                'lf': np.array([
                    lm.logp(w[0], () if u == 26 else (ALPHABET[u],)) for u in range(27)]),
                'last': ALPHABET.index(w[-1]),
                'first': ALPHABET.index(w[0]),
                'letters': [ALPHABET.index(c) for c in w],
            })

    # ----------------------------------------------------------------
    def init_q(self, kind='prior', rng=None, concentration=1.0):
        q = np.tile(self.prior, (self.V, 1))
        if kind == 'random':
            q = rng.dirichlet(self.prior * concentration, size=self.V)
        elif kind == 'freq':
            f = np.array([self.freq[t] for t in self.types], dtype=float)
            f = f / f.max()
            q = q * (1.0 + f[:, None])
            q /= q.sum(axis=1, keepdims=True)
        return q

    # ----------------------------------------------------------------
    def emission_tables(self, q):
        """Mscore[v, u, l], Mchunk[v, u, l]: best chunk emission from state u
        ending in letter l, for every token type v."""
        lq = np.log(np.clip(q, 1e-30, None))
        lq1 = lq[:, :26]                       # (V, 26)
        lq2 = lq[:, 26:].reshape(self.V, 26, 26)  # (V, 26, 26) c1, c2
        Ms = np.empty((self.V, 27, 27), dtype=np.float32)
        Mc = np.empty((self.V, 27, 27), dtype=np.int16)
        for u in range(27):
            s1 = lq1 + self.lm1[u][None, :]                     # (V,26) end l
            s2 = lq2 + self.lm1[u][None, :, None] + self.lm2[None, :, :]  # (V,c1,c2)
            best_c1 = s2.argmax(axis=1)                          # (V, c2)
            best2 = s2.max(axis=1)                               # (V, c2)
            Ms[:, u, :26] = s1
            Mc[:, u, :26] = np.arange(26)[None, :]
            better = best2 > s1
            Ms[:, u, :26] = np.where(better, best2, s1)
            Mc[:, u, :26] = np.where(better, 26 + best_c1 * 26 + np.arange(26)[None, :], np.arange(26)[None, :])
        return Ms, Mc

    # ----------------------------------------------------------------
    def word_spans(self, tok_ids_line, lq_line):
        """For each start position, list of (lex_id, k, pattern, span_score, last)."""
        n = len(tok_ids_line)
        starts = [[] for _ in range(n)]
        A = lq_line  # (n, 702) log q per token position
        for wi, wd in enumerate(self.lex):
            L = wd['L']
            letters = wd['letters']
            kmin = (L + 1) // 2
            kmax = min(L, 8)
            for k in range(kmin, kmax + 1):
                n2 = L - k  # number of 2-letter tokens
                if n2 < 0 or n2 > k:
                    continue
                # enumerate subsets of positions of size n2
                for pos2 in _combinations(k, n2):
                    lens = [2 if j in pos2 else 1 for j in range(k)]
                    if sum(lens) != L:
                        continue
                    chunks = []
                    off = 0
                    for ln in lens:
                        a = letters[off]
                        if ln == 1:
                            chunks.append(a)
                        else:
                            chunks.append(26 + a * 26 + letters[off + 1])
                        off += ln
                    for i in range(n - k + 1):
                        sc = 0.0
                        for j in range(k):
                            sc += A[i + j, chunks[j]]
                        starts[i].append((wi, k, tuple(lens), sc, wd['last']))
        return starts

    # ----------------------------------------------------------------
    def viterbi_line(self, tok_ids_line, Ms, Mc, lam):
        n = len(tok_ids_line)
        dp = [[NEG] * 27 for _ in range(n + 1)]
        bp = [[None] * 27 for _ in range(n + 1)]
        dp[0][26] = 0.0
        log_lam = math.log(lam)
        lq_line = self._lq[tok_ids_line]  # (n, 702)
        starts = self.word_spans(tok_ids_line, lq_line)
        Msl = [Ms[t].tolist() for t in tok_ids_line]
        Mcl = [Mc[t].tolist() for t in tok_ids_line]
        for i in range(n):
            row = dp[i]
            dpi1 = dp[i + 1]
            bpi1 = bp[i + 1]
            Mi = Msl[i]
            Mci = Mcl[i]
            for u in range(27):
                du = row[u]
                if du <= NEG / 2:
                    continue
                Mu = Mi[u]
                Mcu = Mci[u]
                for l in range(26):
                    val = du + Mu[l] + log_lam
                    if val > dpi1[l]:
                        dpi1[l] = val
                        bpi1[l] = (i, 0, Mcu[l], u)
            if starts[i]:
                cache = {}
                for (wi, k, pattern, sc, last) in starts[i]:
                    j = i + k
                    f = self.lex[wi]['first']
                    got = cache.get(f)
                    if got is None:
                        lf = self.lm1[:, f]
                        best = NEG
                        bu = -1
                        for u in range(27):
                            v = row[u] + lf[u]
                            if v > best:
                                best = v
                                bu = u
                        got = (best, bu)
                        cache[f] = got
                    best, bu = got
                    if bu < 0:
                        continue
                    val = best + sc + self.lex[wi]['logp'] + math.log(1 - lam)
                    if val > dp[j][last]:
                        dp[j][last] = val
                        bp[j][last] = (i, 1, (wi, pattern, bu), -1)
        end = max(range(27), key=lambda l: dp[n][l])
        if dp[n][end] <= NEG / 2:
            return None, None
        # backtrack
        chunks = [None] * n
        words = []
        pos, st = n, end
        while pos > 0:
            prev = bp[pos][st]
            if prev is None:
                return None, None
            i, kind, data, u = prev
            if kind == 0:
                chunks[i] = data
                st = u
                pos = i
            else:
                wi, pattern, bu = data
                off = 0
                for j, ln in enumerate(pattern):
                    # chunk for token i+j
                    wd = self.lex[wi]
                    if ln == 1:
                        chunks[i + j] = wd['letters'][off]
                    else:
                        chunks[i + j] = 26 + wd['letters'][off] * 26 + wd['letters'][off + 1]
                    off += ln
                words.append((i, wi, pattern))
                st = bu
                pos = i
        return chunks, words

    # ----------------------------------------------------------------
    def run(self, restarts=3, rounds=8, lam=0.5, alpha=0.5, seed=20261216, verbose=False, fixed=None):
        rng = random.Random(seed)
        best = None
        for r in range(restarts):
            if r == 0:
                q = self.init_q('prior')
            elif r == 1:
                q = self.init_q('freq')
            else:
                q = self.init_q('random', rng, concentration=0.5)
            for it in range(rounds):
                Ms, Mc = self.emission_tables(q)
                self._lq = np.log(np.clip(q, 1e-30, None))
                counts = np.zeros((self.V, NC))
                token_chunks = []
                n_words = 0
                for line_ids in self.tok_ids:
                    chunks, words = self.viterbi_line(line_ids, Ms, Mc, lam)
                    if chunks is None:
                        chunks = [0] * len(line_ids)
                        words = []
                    token_chunks.extend(chunks)
                    n_words += len(words)
                    for t, c in zip(line_ids, chunks):
                        counts[t, c] += 1
                q = counts + alpha * self.prior[None, :]
                q /= q.sum(axis=1, keepdims=True)
                # pin the token-length marginal to the fixed prior
                m1 = q[:, :26].sum(axis=1, keepdims=True)
                m2 = q[:, 26:].sum(axis=1, keepdims=True)
                lp = self.length_prior
                q[:, :26] *= (1 - lp) / np.clip(m1, 1e-12, None)
                q[:, 26:] *= lp / np.clip(m2, 1e-12, None)
                if fixed:
                    for t, c in fixed.items():
                        tid = self.type_id[t] if isinstance(t, str) else t
                        q[tid] = 0.0
                        q[tid, c] = 1.0
                # score
                decoded = _decode_lines(self.tokens_by_line, token_chunks)
                score = self.lm.score(''.join(decoded))
                if verbose:
                    print(f'  restart {r} round {it}: lm {score:.1f} words {n_words}', flush=True)
            if best is None or score > best['score']:
                best = {'score': score, 'restart': r, 'q': q.copy(),
                        'token_chunks': token_chunks, 'decoded': decoded}
        return best


def _combinations(k, n2):
    """All subsets of range(k) of size n2 (as sorted tuples)."""
    if n2 == 0:
        yield ()
        return
    from itertools import combinations
    yield from combinations(range(k), n2)


def _decode_lines(tokens_by_line, token_chunks):
    out = []
    pos = 0
    for line in tokens_by_line:
        out.append(''.join(chunk_str(c) for c in token_chunks[pos:pos + len(line)]))
        pos += len(line)
    return out
