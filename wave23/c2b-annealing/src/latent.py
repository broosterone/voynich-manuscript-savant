"""Latent-class initialisation of the atom-to-letter key.

Idea (from the C2 report's "next test"): every token boundary joins the last
letter of one token to the first letter of the next, and those two letters
are consecutive letters of the Latin stream, so their pair follows Latin
bigram statistics.  The same holds within a token for its first and last
letter.  With A[a, l1] = P(atom a encodes l1 at a left position),
B[b, l2] = P(atom b encodes l2 at a right position) and N the Latin letter
bigram matrix, the observed atom-pair count matrix factorises as

    M[a, b] ~ sum_{l1, l2} A[a, l1] N[l1, l2] B[b, l2]

which we fit by EM (N fixed).  The atom letter distributions A, B of the
two matrices are then combined into an initial q over letters per atom.
"""
from __future__ import annotations

import numpy as np


def latin_bigram_matrix(lm_lines):
    N = np.zeros((26, 26))
    for line in lm_lines:
        letters = [ord(c) - 97 for c in line.lower() if "a" <= c <= "z"]
        for x, y in zip(letters, letters[1:]):
            N[x, y] += 1
    N += 1e-3
    N /= N.sum()
    return N


def factorise(M, N, iters=300, seed=0, tol=1e-9):
    """EM for M ~ A N B^T with A rows and B rows summing to 1."""
    rng = np.random.default_rng(seed)
    na, nb = M.shape
    A = rng.dirichlet(np.ones(26), size=na)
    B = rng.dirichlet(np.ones(26), size=nb)
    prev = -np.inf
    for it in range(iters):
        AN = A @ N                      # (na, 26)
        NB = N @ B.T                    # (26, nb)
        Z = AN @ B.T                    # (na, nb)
        Z = np.maximum(Z, 1e-300)
        W = M / Z
        ll = float(np.sum(M * np.log(Z)))
        A *= W @ NB.T
        B *= W.T @ AN
        A /= np.maximum(A.sum(axis=1, keepdims=True), 1e-300)
        B /= np.maximum(B.sum(axis=1, keepdims=True), 1e-300)
        if ll - prev < tol * abs(ll):
            prev = ll
            break
        prev = ll
    return A, B, prev


def atom_pair_matrices(corpus):
    """M1: (last atom of token, first atom of next token) counts.
    M2: (first atom of token, last atom of token) counts for tokens with >= 2 atoms."""
    na = len(corpus.vocab)
    M1 = np.zeros((na, na))
    M2 = np.zeros((na, na))
    for line in corpus.tokens_by_line:
        ids = [[corpus.vocab[a] for a in seq] for seq in line]
        for cur, nxt in zip(ids, ids[1:]):
            M1[cur[-1], nxt[0]] += 1
        for t in ids:
            if len(t) >= 2:
                M2[t[0], t[-1]] += 1
    return M1, M2


def latent_init(corpus, N, inits=8, iters=300, seed=0):
    """Return q0 (na x 26), normalised, from the latent-class factorisation."""
    M1, M2 = atom_pair_matrices(corpus)
    na = len(corpus.vocab)
    best = None
    for s in range(inits):
        A1, B1, ll1 = factorise(M1, N, iters=iters, seed=seed * 100 + s)
        A2, B2, ll2 = factorise(M2, N, iters=iters, seed=seed * 100 + 50 + s)
        total = ll1 + ll2
        if best is None or total > best[0]:
            best = (total, A1, B1, A2, B2, ll1, ll2)
    _, A1, B1, A2, B2, ll1, ll2 = best
    Q = A1 + B1 + A2 + B2
    Q = np.maximum(Q, 1e-12)
    Q /= Q.sum(axis=1, keepdims=True)
    return Q, {"ll_boundary": ll1, "ll_within": ll2}

def factorise_shared(M, N, iters=500, seed=0, tol=1e-10):
    """EM for M ~ K N K^T with a single atom->letter matrix K (rows sum to 1).

    Each observed atom pair (a, b) is a draw of adjacent Latin letters
    (l1, l2) ~ N, emitted by a and b.  The M-step updates K from both the
    left and the right role of every atom.
    """
    rng = np.random.default_rng(seed)
    na = M.shape[0]
    K = rng.dirichlet(np.ones(26), size=na)
    prev = -np.inf
    for it in range(iters):
        KN = K @ N                       # (na, 26)
        Z = K @ N @ K.T                  # (na, na)
        Z = np.maximum(Z, 1e-300)
        W = M / Z
        ll = float(np.sum(M * np.log(Z)))
        upd = W @ KN                     # left role:  sum_b W[a,b] * (K N)[b,l]
        upd += W.T @ KN                  # right role: sum_b W[b,a] * (K N)[b,l]
        K *= upd
        K /= np.maximum(K.sum(axis=1, keepdims=True), 1e-300)
        if ll - prev < tol * abs(ll):
            prev = ll
            break
        prev = ll
    return K, prev


def latent_init_shared(corpus, N, inits=8, iters=500, seed=0):
    """q0 from the shared-K factorisation of the token-bigram count matrices."""
    M1, M2 = atom_pair_matrices(corpus)
    M = M1 + M2
    best = None
    for s in range(inits):
        K, ll = factorise_shared(M, N, iters=iters, seed=seed * 100 + s)
        if best is None or ll > best[0]:
            best = (ll, K)
    ll, K = best
    Q = np.maximum(K, 1e-12)
    Q /= Q.sum(axis=1, keepdims=True)
    return Q, {"ll_shared": ll}

