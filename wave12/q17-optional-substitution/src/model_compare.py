"""Post-hoc descriptive comparison of substitution models (aggregate 2x4 table).

With a binary covariate the cross-fitted score depends only on the per-fold
2x4 aggregate table (covered/clear x member). This script fits several named
models on the training folds and reports the held-out log-likelihood gain
over the null.
"""
import json
import sys

sys.path.insert(0, 'src')
import numpy as np
from scipy.optimize import minimize

from q17lib import FAMILY, attach_counts, assign_folds, build_sites, load_rows

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
MODELS = {
    'pair_f<-k': [(3, 0)],
    'pair_p<-k': [(2, 0)],
    'pair_t<-k': [(1, 0)],
    'pair_p<-t': [(2, 1)],
    'pair_f<-t': [(3, 1)],
    'pair_p<-f': [(2, 3)],
    'oneleg_vs_twoleg': [((2, 0), (2, 1), (3, 0), (3, 1))],
    'two_p<-k_f<-t': [(2, 0), (3, 1)],
    'two_p<-k_f<-k': [(2, 0), (3, 0)],
    'two_p<-t_f<-k': [(2, 1), (3, 0)],
    'full_3df': [(0, 3), (1, 3), (2, 3)],
}


def contrast_beta(spec, beta):
    v = np.zeros(4)
    for i, item in enumerate(spec):
        pairs = item if isinstance(item[0], tuple) else [item]
        for (g, l) in pairs:
            v[g] += beta[i]
            v[l] -= beta[i]
    return v


def ll(A, N1, theta, beta):
    return float(np.dot(beta, A) - N1 * np.log(np.sum(theta * np.exp(beta))))


def fit(spec, A, N1, theta, n_params):
    if n_params == 1:
        from q17lib import _newton_pair
        # reuse Newton through the general objective with numeric gradient descent
        def neg(b):
            return -ll(A, N1, theta, contrast_beta(spec, b))
        r = minimize(neg, [0.0], method='Nelder-Mead', options={'xatol': 1e-8, 'fatol': 1e-10})
        return r.x
    def neg(b):
        return -ll(A, N1, theta, contrast_beta(spec, b))
    r = minimize(neg, np.zeros(n_params), method='BFGS', options={'gtol': 1e-9})
    return r.x


out = {}
for name, fn in [('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')]:
    ds = attach_counts(build_sites(load_rows(f'{DATA}/{fn}', name)))
    folds, _ = assign_folds(ds)
    gains = {m: 0.0 for m in MODELS}
    gains['null'] = 0.0
    for f in range(5):
        tr = [s for s, fo in zip(ds, folds) if fo != f]
        te = [s for s, fo in zip(ds, folds) if fo == f]
        if not te:
            continue
        T = np.zeros(4)
        for s in tr:
            T += s['n0'] + s['n1']
        theta = T / T.sum()
        Atr = sum((s['n1'] for s in tr), np.zeros(4)); Ntr = sum(s['N1'] for s in tr)
        Ate = sum((s['n1'] for s in te), np.zeros(4)); Nte = sum(s['N1'] for s in te)
        for mname, spec in MODELS.items():
            npar = len(spec)
            b = fit(spec, Atr, Ntr, theta, npar)
            beta = contrast_beta(spec, b)
            gains[mname] += ll(Ate, Nte, theta, beta)
    out[name] = {k: round(v, 3) for k, v in sorted(gains.items(), key=lambda kv: -kv[1])}
    print(name, out[name])
json.dump(out, open('data/model_compare.json', 'w'), indent=1)
