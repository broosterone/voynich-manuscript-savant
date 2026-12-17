"""Observation models and the pre-registered GLRT classifier for X3.

Darkness units: everything is expressed relative to the mean post-event
deposit of the 5 s pause profile, so that the mean darkness of that profile
is the D5 median core depth 0.3926.  Under the free-gain observation model
(O2) only the ratio sigma / 0.3926 matters, so this normalization costs no
generality.
"""
import numpy as np
from inkmodel import (profile, pre_profile, prep, total, stroke_bins, pause,
                      P_TIP, LAMBDA, SPEED, K, C, move)

DEPTH_REF = 0.3926          # D5 median core depth on f76v
BIN_MM = 5.0
LENGTH = 100.0
NB = int(LENGTH / BIN_MM)   # 20 post-event bins
PRE = np.array(pre_profile())          # 5 pre-event bins, nL/mm
F0 = total(prep())                     # pre-event charge fraction, 0.743108

# --- profile library -------------------------------------------------------
Q_A = np.array(profile('pause', 5.0))
Q_SCALE = Q_A.mean()
Q_A_N = Q_A / Q_SCALE

F_GRID = np.round(np.arange(F0, 1.0000001, 0.001), 10)
if F_GRID[-1] != 1.0:
    F_GRID = np.append(F_GRID, 1.0)


def dip_profile(f, tip_only=False, added=None):
    pre = prep()
    if tip_only:
        x = min(1.0, pre[0] + added / P_TIP)
        state = (x, pre[1])
    else:
        state = (f, f)
    _, dep = stroke_bins(state, LENGTH, BIN_MM)
    return np.array(dep)


Q_B = np.array([dip_profile(f) for f in F_GRID]) / Q_SCALE


def q_vector(post):
    """Full observed profile: 5 pre-event bins then the post-event bins."""
    return np.concatenate([PRE, post]) / Q_SCALE


Q_PRE_N = PRE / Q_SCALE


def _perp(q):
    q = np.asarray(q, dtype=float)
    qp = q - q.mean()
    return qp, float(qp @ qp)


def rss_free(y, q):
    """Least-squares residual with free gain and offset (O2), single y."""
    yp = y - y.mean()
    qp, ss = _perp(q)
    if ss == 0:
        return float(yp @ yp)
    return float(yp @ yp - (yp @ qp) ** 2 / ss)


def rss_free_many(Y, q):
    """Same for a matrix of replicates Y (n_rep x n_bins)."""
    Yp = Y - Y.mean(axis=1, keepdims=True)
    qp, ss = _perp(q)
    yy = np.einsum('ij,ij->i', Yp, Yp)
    if ss == 0:
        return yy
    return yy - (Yp @ qp) ** 2 / ss


def rss_known_many(Y, q, g):
    """Residual with known gain and zero offset (O1)."""
    q = np.asarray(q, dtype=float)
    return np.einsum('ij,ij->i', Y - g * q, Y - g * q)


def profile_matrix(post):
    """Full-profile matrix (n x bins) for a set of post-event profiles."""
    return np.hstack([np.tile(Q_PRE_N, (post.shape[0], 1)), post / Q_SCALE])


def generate(full, sigma, n_rep, rng, kind='additive'):
    """Noisy darkness replicates of a full observed profile (normalized units)."""
    full = np.asarray(full, dtype=float)
    if kind == 'additive':
        noise = sigma * rng.standard_normal((n_rep, full.size))
        return full[None, :] + noise
    if kind == 'multiplicative':
        noise = rng.standard_normal((n_rep, full.size))
        return full[None, :] * np.exp(sigma * noise - sigma ** 2 / 2)
    raise ValueError(kind)


def classify(Y, q_null, q_alts, sigma, obs='O2', g0=1.0,
             n_par_null=2, n_par_alt=3):
    """Pre-registered BIC-GLRT.

    q_null may be one profile or a list (a family profiled under the null).
    Returns dict with the score S = n ln(RSS_null/RSS_alt) (positive favours
    the alternative family), the BIC decision, and the fitted alternative.
    """
    n = Y.shape[1]
    nulls = q_null if isinstance(q_null, (list, tuple)) else [q_null]
    if obs == 'O2':
        rss0 = np.min(np.stack([rss_free_many(Y, q) for q in nulls]), axis=0)
        R = np.stack([rss_free_many(Y, q) for q in q_alts], axis=1)
        rss1 = R.min(axis=1)
        which = R.argmin(axis=1)
    elif obs == 'O1':
        rss0 = np.min(np.stack([rss_known_many(Y, q, g0) for q in nulls]), axis=0)
        R = np.stack([rss_known_many(Y, q, g0) for q in q_alts], axis=1)
        rss1 = R.min(axis=1)
        which = R.argmin(axis=1)
    else:
        raise ValueError(obs)
    tiny = 1e-300
    score = n * np.log(np.maximum(rss0, tiny) / np.maximum(rss1, tiny))
    call_alt = score > (n_par_alt - n_par_null) * np.log(n)
    return {'score': score, 'call_alt': call_alt, 'rss0': rss0,
            'rss1': rss1, 'which': which}


def auc(pos, neg):
    """AUC that pos scores higher than neg."""
    pos = np.asarray(pos); neg = np.asarray(neg)
    allv = np.concatenate([pos, neg])
    order = allv.argsort()
    ranks = np.empty_like(order, dtype=float)
    ranks[order] = np.arange(1, allv.size + 1)
    # average ranks for ties
    sorted_vals = allv[order]
    i = 0
    while i < sorted_vals.size:
        j = i
        while j + 1 < sorted_vals.size and sorted_vals[j + 1] == sorted_vals[i]:
            j += 1
        if j > i:
            avg = (i + j) / 2 + 1
            ranks[order[i:j + 1]] = avg
        i = j + 1
    rp = ranks[:pos.size].sum()
    return (rp - pos.size * (pos.size + 1) / 2) / (pos.size * neg.size)
