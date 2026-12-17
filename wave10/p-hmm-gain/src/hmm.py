#!/usr/bin/env python3
"""Discrete HMM with batched scaled forward-backward and Baum-Welch EM.

Pure numpy. Sequences are padded into a matrix sorted by descending length so
that at time step t only the first n_t rows are active.

Written for workstream P (HMM gain), Voynich assault wave 10. No file output.
"""
import numpy as np


def pack(seqs):
    """Sort sequences by descending length and pad. Returns obs, lengths, order."""
    lengths_orig = np.array([len(s) for s in seqs], dtype=np.int64)
    order = np.argsort(-lengths_orig, kind="stable")
    lengths = lengths_orig[order]
    Lmax = int(lengths[0]) if len(seqs) else 0
    obs = np.zeros((len(seqs), Lmax), dtype=np.int64)
    for row, oi in enumerate(order):
        L = int(lengths[row])
        obs[row, :L] = seqs[oi]
    return obs, lengths, order


def _active_counts(lengths):
    """n_t = number of rows with length > t, for t = 0..Lmax-1 (lengths sorted desc)."""
    Lmax = int(lengths[0]) if len(lengths) else 0
    neg = -lengths
    return np.array([np.searchsorted(neg, -t, side="left") for t in range(Lmax)],
                    dtype=np.int64)


def forward(obs, lengths, n_t, pi, A, BT):
    """Scaled forward pass. BT is (M, K). Returns alpha (P,L,K), c (P,L), ll (P,)."""
    P, Lmax = obs.shape
    K = A.shape[0]
    alpha = np.zeros((P, Lmax, K), dtype=np.float64)
    c = np.ones((P, Lmax), dtype=np.float64)
    for t in range(Lmax):
        n = n_t[t]
        if n == 0:
            break
        if t == 0:
            a = pi[None, :] * BT[obs[:n, 0]]
        else:
            a = (alpha[:n, t - 1] @ A) * BT[obs[:n, t]]
        s = a.sum(axis=1)
        s = np.maximum(s, 1e-300)
        c[:n, t] = s
        alpha[:n, t] = a / s[:, None]
    ll = np.log(c).sum(axis=1)
    return alpha, c, ll


def backward(obs, lengths, n_t, A, BT, c):
    """Scaled backward pass matching forward scaling. Returns beta (P,L,K)."""
    P, Lmax = obs.shape
    K = A.shape[0]
    beta = np.zeros((P, Lmax, K), dtype=np.float64)
    # rows whose last token is at Lmax-1: beta = 1
    n_last = n_t[Lmax - 1]
    beta[:n_last, Lmax - 1] = 1.0
    for t in range(Lmax - 2, -1, -1):
        n_cur = n_t[t]
        n_next = n_t[t + 1]
        if n_cur == 0:
            break
        b = np.ones((n_cur, K), dtype=np.float64)
        if n_next > 0:
            w = BT[obs[:n_next, t + 1]] * beta[:n_next, t + 1]
            b[:n_next] = (w @ A.T) / c[:n_next, t + 1][:, None]
        beta[:n_cur, t] = b
    return beta


def e_step(obs, lengths, n_t, pi, A, BT):
    alpha, c, ll = forward(obs, lengths, n_t, pi, A, BT)
    beta = backward(obs, lengths, n_t, A, BT, c)
    return alpha, beta, c, ll


def accumulate(obs, lengths, n_t, alpha, beta, c, A, BT, K, M):
    """Sufficient statistics (expected counts) from scaled alpha/beta."""
    P, Lmax = obs.shape
    pi_acc = np.zeros(K)
    A_acc = np.zeros((K, K))
    B_acc = np.zeros((K, M))
    for t in range(Lmax):
        n = n_t[t]
        if n == 0:
            break
        gamma = alpha[:n, t] * beta[:n, t]
        gamma /= np.maximum(gamma.sum(axis=1, keepdims=True), 1e-300)
        if t == 0:
            pi_acc += gamma.sum(axis=0)
        # emission counts: B_acc[k, v] += sum over rows with obs=v of gamma[k]
        for k in range(K):
            B_acc[k] += np.bincount(obs[:n, t], weights=gamma[:, k], minlength=M)
        if t + 1 < Lmax:
            n2 = n_t[t + 1]
            if n2 > 0:
                w = BT[obs[:n2, t + 1]] * beta[:n2, t + 1] / c[:n2, t + 1][:, None]
                A_acc += A * np.einsum("pk,pm->km", alpha[:n2, t], w)
    return pi_acc, A_acc, B_acc


def m_step(pi_acc, A_acc, B_acc, s_pi=0.05, s_A=0.05, s_B=0.3):
    K = len(pi_acc)
    M = B_acc.shape[1]
    pi = (pi_acc + s_pi) / (pi_acc.sum() + K * s_pi)
    A = (A_acc + s_A) / (A_acc.sum(axis=1, keepdims=True) + K * s_A)
    B = (B_acc + s_B) / (B_acc.sum(axis=1, keepdims=True) + M * s_B)
    return pi, A, B


def fit_hmm(seqs, M, K, p_uni, seed=0, max_iter=40, tol=1e-6, verbose=False):
    """Baum-Welch EM. Returns (pi, A, B, train_ll, n_iter)."""
    obs, lengths, _ = pack(seqs)
    n_t = _active_counts(lengths)
    rng = np.random.default_rng(seed)
    K = int(max(2, min(K, M)))
    pi = rng.dirichlet(np.ones(K))
    A = rng.dirichlet(np.full(K, 0.8), size=K)
    W = rng.gamma(0.5, 1.0, size=(K, M))
    B = (p_uni[None, :] + 1e-5) * W
    B /= B.sum(axis=1, keepdims=True)

    prev_ll = -np.inf
    n_iter = 0
    for it in range(max_iter):
        BT = np.ascontiguousarray(B.T)
        alpha, beta, c, ll = e_step(obs, lengths, n_t, pi, A, BT)
        total_ll = float(ll.sum())
        pi_acc, A_acc, B_acc = accumulate(obs, lengths, n_t, alpha, beta, c, A, BT, K, M)
        pi, A, B = m_step(pi_acc, A_acc, B_acc)
        n_iter = it + 1
        if verbose:
            print(f"  iter {it+1}: ll={total_ll:.3f}")
        if np.isfinite(prev_ll) and abs(total_ll - prev_ll) / max(1.0, abs(prev_ll)) < tol:
            break
        prev_ll = total_ll
    return pi, A, B, prev_ll, n_iter


def score_hmm(seqs, pi, A, B):
    """Total log-likelihood (natural log) and token count of seqs under the model."""
    obs, lengths, _ = pack(seqs)
    n_t = _active_counts(lengths)
    BT = np.ascontiguousarray(B.T)
    _, _, ll = forward(obs, lengths, n_t, pi, A, BT)
    return float(ll.sum()), int(lengths.sum())


def score_hmm_seq(seqs, pi, A, B):
    """Per-sequence log-likelihood (natural log), in the input order."""
    obs, lengths, order = pack(seqs)
    n_t = _active_counts(lengths)
    BT = np.ascontiguousarray(B.T)
    _, _, ll = forward(obs, lengths, n_t, pi, A, BT)
    out = np.empty(len(seqs), dtype=np.float64)
    out[order] = ll
    return out


def unigram_logprobs(seqs, M, smoothing=0.5):
    counts = np.zeros(M)
    for s in seqs:
        counts += np.bincount(s, minlength=M)
    p = (counts + smoothing) / (counts.sum() + M * smoothing)
    return p


def bigram_logprobs(seqs, M, p_uni, lam):
    """Interpolated bigram counts. Returns log P(next|prev) table (M,M); prev=M-1? no.

    Line-initial tokens use the unigram (handled by the caller). Here the table is
    over (prev, next) for M symbols.
    """
    C = np.zeros((M, M))
    for s in seqs:
        for a, b in zip(s[:-1], s[1:]):
            C[a, b] += 1.0
    row = C.sum(axis=1, keepdims=True)
    p_ml = np.divide(C, row, out=np.zeros_like(C), where=row > 0)
    P = lam * p_ml + (1 - lam) * p_uni[None, :]
    return P


def score_unigram(seqs, p_uni):
    """Total log-likelihood and token count under a unigram."""
    ll = 0.0
    N = 0
    logp = np.log(np.maximum(p_uni, 1e-300))
    for s in seqs:
        if len(s) == 0:
            continue
        N += len(s)
        ll += float(logp[s].sum())
    return ll, N


def score_markov(seqs, p_next, p_uni):
    """Total log-likelihood and token count; the first token of a sequence uses the
    unigram, all later tokens the conditional table p_next (M, M)."""
    ll = 0.0
    N = 0
    log_init = np.log(np.maximum(p_uni, 1e-300))
    log_p = np.log(np.maximum(p_next, 1e-300))
    for s in seqs:
        if len(s) == 0:
            continue
        N += len(s)
        ll += float(log_init[s[0]])
        if len(s) > 1:
            ll += float(log_p[s[:-1], s[1:]].sum())
    return ll, N
