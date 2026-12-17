"""Exploratory (NOT pre-registered) robustness checks.

E1: the classifier's model parameters p and lambda are unknown (profiled over
    a grid) although the data are generated from the nominal p = 1/3,
    lambda = ln2/5.  The other project states these are arbitrary choices.
E2: correlated noise across bins (AR(1), correlation length 10 mm) instead of
    independent noise.
E3: full post-event window only (no pre-event bins).

Usage: python3 src/explore.py [e1 e2 e3]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, '..', 'data')

from inkmodel import C, SPEED, demand
from classify import (DEPTH_REF, F0, F_GRID, Q_A, Q_PRE_N, Q_SCALE, auc,
                      classify, generate, q_vector, rss_free_many)

NREP = 2000
Z_GRID = [0.0, 0.0069, 0.0319, 0.0569, 0.1069, 0.1569, 0.2069, 0.2569]
SIGMA_D = [0.03, 0.05, 0.082]
K0 = demand(SPEED) * SPEED / C          # 1/12, independent of p and lambda


def total_p(state, p):
    return p * state[0] + (1 - p) * state[1]


def move_gen(state, time, p, lam, touch):
    x, y = state
    a = -(1 - p) * lam - (K0 if touch else 0.0) / p
    b = (1 - p) * lam
    c = p * lam
    d = -p * lam
    m = (a + d) / 2
    h = np.hypot((a - d) / 2, np.sqrt(b * c))
    if h == 0:
        return (x, y)
    up, lo = m + h, m - h
    g = (np.exp(up * time) - np.exp(lo * time)) / (2 * h)
    return (x * np.exp(lo * time) + g * ((a - lo) * x + b * y),
            y * np.exp(lo * time) + g * (c * x + (d - lo) * y))


def stroke_gen(state, length, p, lam, bin_mm=5.0, speed=SPEED):
    n = int(round(length / bin_mm))
    ds = length / n
    dep = []
    for _ in range(n):
        s0 = state
        state = move_gen(state, ds / speed, p, lam, True)
        dep.append((total_p(s0, p) - total_p(state, p)) * C / ds * 1000.0)
    return state, np.array(dep)


def prep_gen(length, p, lam):
    state = (1.0, 1.0)
    for _ in range(int(round(length * 10))):
        state = move_gen(state, 0.1 / SPEED, p, lam, True)
    return state


def lib_from(p, lam):
    """Return (pre bins, post-event pause profile, post-event dip profiles)."""
    pre = prep_gen(25.0, p, lam)
    _, pre_dep = stroke_gen((1.0, 1.0), 25.0, p, lam)
    paused = move_gen(pre, 5.0, p, lam, False)
    qA = stroke_gen(paused, 100.0, p, lam)[1]
    qB = np.array([stroke_gen((f, f), 100.0, p, lam)[1] for f in F_GRID])
    scale = qA.mean()
    return pre_dep / scale, qA / scale, qB / scale


P_GRID = [1 / 5, 1 / 3, 1 / 2]
L_GRID = [np.log(2) / 10, np.log(2) / 5, np.log(2) / 2.5]
LIBS = [lib_from(p, l) for p in P_GRID for l in L_GRID]

Q_PRE_TRUE, Q_A_TRUE, Q_B_TRUE = lib_from(1 / 3, np.log(2) / 5)
Q_A_FULL = np.concatenate([Q_PRE_TRUE, Q_A_TRUE])
ALTS_TRUE = np.hstack([np.tile(Q_PRE_TRUE, (len(F_GRID), 1)), Q_B_TRUE])


def classify_uncertain(Y):
    best0 = np.full(Y.shape[0], np.inf)
    best1 = np.full(Y.shape[0], np.inf)
    which = np.zeros(Y.shape[0], dtype=int)
    for pre, qA, qB in LIBS:
        fullA = np.concatenate([pre, qA])
        fullB = np.hstack([np.tile(pre, (len(qB), 1)), qB])
        best0 = np.minimum(best0, rss_free_many(Y, fullA))
        R = np.stack([rss_free_many(Y, q) for q in fullB], axis=1)
        m = R.min(axis=1)
        idx = R.argmin(axis=1)
        upd = m < best1
        best1[upd] = m[upd]
        which[upd] = idx[upd]
    n = Y.shape[1]
    score = n * np.log(np.maximum(best0, 1e-300) / np.maximum(best1, 1e-300))
    return {'score': score, 'call_alt': score > np.log(n), 'which': which}


def k_of(z):
    return int(np.argmin(np.abs(F_GRID - (F0 + z))))


def e1():
    rows = ['sigma_D,z,p_BA,p_AB,BER,AUC']
    for sd in SIGMA_D:
        sn = sd / DEPTH_REF
        for z in Z_GRID:
            rng = np.random.default_rng(4242 + int(1000 * sd) + int(1e4 * z))
            k = k_of(z)
            YA = generate(Q_A_FULL, sn, NREP, rng)
            YB = generate(ALTS_TRUE[k], sn, NREP, rng)
            rA = classify_uncertain(YA)
            rB = classify_uncertain(YB)
            pba = float(rA['call_alt'].mean())
            pab = float(1 - rB['call_alt'].mean())
            rows.append(",".join([f"{sd:.3f}", f"{z:.4f}", f"{pba:.4f}", f"{pab:.4f}",
                                  f"{0.5*(pba+pab):.4f}", f"{auc(rB['score'], rA['score']):.4f}"]))
    with open(os.path.join(DATA, 'explore_params.csv'), 'w') as fh:
        fh.write("\n".join(rows) + "\n")
    print("\n".join(rows))


def ar1_noise(full, sigma, n_rep, rng, corr_len_mm=10.0, bin_mm=5.0):
    phi = np.exp(-bin_mm / corr_len_mm)
    n = full.size
    eps = np.zeros((n_rep, n))
    eps[:, 0] = rng.standard_normal(n_rep)
    for j in range(1, n):
        eps[:, j] = phi * eps[:, j - 1] + np.sqrt(1 - phi ** 2) * rng.standard_normal(n_rep)
    return full[None, :] + sigma * eps


def e2():
    rows = ['sigma_D,z,p_BA,p_AB,BER,AUC']
    qA_class = Q_A_FULL
    for sd in SIGMA_D:
        sn = sd / DEPTH_REF
        for z in Z_GRID:
            rng = np.random.default_rng(808 + int(1000 * sd) + int(1e4 * z))
            k = k_of(z)
            YA = ar1_noise(qA_class, sn, NREP, rng)
            YB = ar1_noise(ALTS_TRUE[k], sn, NREP, rng)
            rA = classify(YA, qA_class, ALTS_TRUE, sn, 'O2')
            rB = classify(YB, qA_class, ALTS_TRUE, sn, 'O2')
            pba = float(rA['call_alt'].mean())
            pab = float(1 - rB['call_alt'].mean())
            rows.append(",".join([f"{sd:.3f}", f"{z:.4f}", f"{pba:.4f}", f"{pab:.4f}",
                                  f"{0.5*(pba+pab):.4f}", f"{auc(rB['score'], rA['score']):.4f}"]))
    with open(os.path.join(DATA, 'explore_ar1.csv'), 'w') as fh:
        fh.write("\n".join(rows) + "\n")
    print("\n".join(rows))


def e3():
    rows = ['sigma_D,z,BER,AUC,p_BA,p_AB']
    for sd in SIGMA_D:
        sn = sd / DEPTH_REF
        for z in Z_GRID:
            rng = np.random.default_rng(1717 + int(1000 * sd) + int(1e4 * z))
            k = k_of(z)
            alts = ALTS_TRUE[:, 5:]
            YA = generate(q_vector(Q_A), sn, NREP, rng)[:, 5:]
            YB = generate(ALTS_TRUE[k], sn, NREP, rng)[:, 5:]
            qA = q_vector(Q_A)[5:]
            resA = classify(YA, qA, alts, sn, 'O2')
            resB = classify(YB, qA, alts, sn, 'O2')
            pba = float(resA['call_alt'].mean())
            pab = float(1 - resB['call_alt'].mean())
            rows.append(",".join([f"{sd:.3f}", f"{z:.4f}", f"{0.5*(pba+pab):.4f}",
                                  f"{auc(resB['score'], resA['score']):.4f}",
                                  f"{pba:.4f}", f"{pab:.4f}"]))
    with open(os.path.join(DATA, 'explore_postonly.csv'), 'w') as fh:
        fh.write("\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == '__main__':
    wanted = sys.argv[1:] or ['e1', 'e2', 'e3']
    for w in wanted:
        print('==', w, '==')
        {'e1': e1, 'e2': e2, 'e3': e3}[w]()
