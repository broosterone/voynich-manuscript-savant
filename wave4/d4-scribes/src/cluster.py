import numpy as np
from scipy.special import logsumexp
from scipy.optimize import linear_sum_assignment


def _sqdist(X, C):
    return ((X[:, None, :] - C[None, :, :]) ** 2).sum(-1)


def kmeans_pp(X, k, rng):
    n = X.shape[0]
    C = [X[rng.integers(n)]]
    d2 = ((X - C[0]) ** 2).sum(1)
    for _ in range(1, k):
        prob = d2 / d2.sum() if d2.sum() > 0 else np.ones(n) / n
        C.append(X[rng.choice(n, p=prob)])
        d2 = np.minimum(d2, ((X - C[-1]) ** 2).sum(1))
    return np.array(C)


def kmeans(X, k, n_restarts=200, seed=0, max_iter=300):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(n_restarts):
        C = kmeans_pp(X, k, rng)
        labels = None
        for _ in range(max_iter):
            D = _sqdist(X, C)
            new = D.argmin(1)
            if labels is not None and np.array_equal(new, labels):
                break
            labels = new
            for j in range(k):
                m = labels == j
                if m.any():
                    C[j] = X[m].mean(0)
        inertia = _sqdist(X, C)[np.arange(len(X)), labels].sum()
        if best is None or inertia < best[0]:
            best = (inertia, labels.copy(), C.copy())
    return best[1], best[2], best[0]


def silhouette(X, labels):
    n = len(X)
    D = np.sqrt(_sqdist(X, X))
    uniq = np.unique(labels)
    s = np.zeros(n)
    for i in range(n):
        own = labels == labels[i]
        own[i] = False
        if own.sum() == 0:
            s[i] = 0.0
            continue
        a = D[i, own].mean()
        b = min(D[i, labels == u].mean() for u in uniq if u != labels[i])
        s[i] = (b - a) / max(a, b) if max(a, b) > 0 else 0.0
    return s.mean()


def calinski_harabasz(X, labels):
    n, d = X.shape
    k = len(np.unique(labels))
    mu = X.mean(0)
    between = sum((labels == j).sum() * ((X[labels == j].mean(0) - mu) ** 2).sum() for j in range(k))
    within = sum(((X[labels == j] - X[labels == j].mean(0)) ** 2).sum() for j in range(k))
    return (between / (k - 1)) / (within / (n - k))


def ari(a, b):
    from math import comb
    a, b = np.asarray(a), np.asarray(b)
    n = len(a)
    _, ai = np.unique(a, return_inverse=True)
    _, bi = np.unique(b, return_inverse=True)
    cont = np.zeros((ai.max() + 1, bi.max() + 1), dtype=int)
    np.add.at(cont, (ai, bi), 1)
    sum_ij = sum(comb(int(x), 2) for x in cont.ravel())
    sum_a = sum(comb(int(x), 2) for x in cont.sum(1))
    sum_b = sum(comb(int(x), 2) for x in cont.sum(0))
    total = comb(n, 2)
    expected = sum_a * sum_b / total
    maxi = 0.5 * (sum_a + sum_b)
    return (sum_ij - expected) / (maxi - expected) if maxi != expected else 0.0


def nmi(a, b):
    a, b = np.asarray(a), np.asarray(b)
    n = len(a)
    _, ai = np.unique(a, return_inverse=True)
    _, bi = np.unique(b, return_inverse=True)
    cont = np.zeros((ai.max() + 1, bi.max() + 1))
    np.add.at(cont, (ai, bi), 1)
    p = cont / n
    pa, pb = p.sum(1), p.sum(0)
    nz = p > 0
    mi = (p[nz] * np.log(p[nz] / (pa[:, None] * pb[None, :])[nz])).sum()
    ha = -(pa[pa > 0] * np.log(pa[pa > 0])).sum()
    hb = -(pb[pb > 0] * np.log(pb[pb > 0])).sum()
    return mi / np.sqrt(ha * hb) if ha * hb > 0 else 0.0


def match_accuracy(a, b):
    """Best-match accuracy with Hungarian assignment."""
    a, b = np.asarray(a), np.asarray(b)
    ua, ai = np.unique(a, return_inverse=True)
    ub, bi = np.unique(b, return_inverse=True)
    M = np.zeros((len(ua), len(ub)))
    np.add.at(M, (ai, bi), 1)
    r, c = linear_sum_assignment(-M)
    return M[r, c].sum() / len(a)


def gmm_diag(X, k, n_restarts=20, seed=0, max_iter=300, tol=1e-6, eps=1e-3):
    n, d = X.shape
    rng = np.random.default_rng(seed)
    best = None
    for r in range(n_restarts):
        if k == 1:
            labels = np.zeros(n, dtype=int)
        else:
            labels, _, _ = kmeans(X, k, n_restarts=5, seed=int(rng.integers(1e9)))
        mus = np.array([X[labels == j].mean(0) if (labels == j).any() else X[rng.integers(n)] for j in range(k)])
        vars_ = np.array([X[labels == j].var(0) + eps if (labels == j).any() else np.ones(d) for j in range(k)])
        pis = np.array([(labels == j).mean() for j in range(k)])
        pis = np.maximum(pis, 1e-6); pis /= pis.sum()
        prev_ll = -np.inf
        ll = None
        for _ in range(max_iter):
            logp = np.zeros((n, k))
            for j in range(k):
                logp[:, j] = (np.log(pis[j]) - 0.5 * np.sum(np.log(2 * np.pi * vars_[j]))
                              - 0.5 * np.sum((X - mus[j]) ** 2 / vars_[j], 1))
            ll = logsumexp(logp, 1).sum()
            if ll - prev_ll < tol:
                break
            prev_ll = ll
            R = np.exp(logp - logsumexp(logp, 1, keepdims=True))
            Nk = R.sum(0)
            pis = np.maximum(Nk / n, 1e-8); pis /= pis.sum()
            mus = (R.T @ X) / Nk[:, None]
            for j in range(k):
                vars_[j] = (R[:, j, None] * (X - mus[j]) ** 2).sum(0) / Nk[j] + eps
        if best is None or ll > best[0]:
            logp = np.zeros((n, k))
            for j in range(k):
                logp[:, j] = (np.log(pis[j]) - 0.5 * np.sum(np.log(2 * np.pi * vars_[j]))
                              - 0.5 * np.sum((X - mus[j]) ** 2 / vars_[j], 1))
            best = (ll, R.argmax(1), mus.copy(), vars_.copy(), pis.copy(), logp)
    ll, labels, mus, vars_, pis, logp = best
    p = (k - 1) + 2 * k * d
    bic = -2 * ll + p * np.log(n)
    return {'labels': labels, 'll': ll, 'bic': bic, 'k': k, 'means': mus, 'vars': vars_, 'pis': pis}


def gmm_full(X, k, n_restarts=10, seed=0, max_iter=300, tol=1e-6, eps=1e-3):
    n, d = X.shape
    rng = np.random.default_rng(seed)
    best = None
    for r in range(n_restarts):
        if k == 1:
            labels = np.zeros(n, dtype=int)
        else:
            labels, _, _ = kmeans(X, k, n_restarts=5, seed=int(rng.integers(1e9)))
        mus = np.array([X[labels == j].mean(0) if (labels == j).any() else X[rng.integers(n)] for j in range(k)])
        covs = [np.cov(X[labels == j].T) + eps * np.eye(d) if (labels == j).sum() > d else np.cov(X.T) + eps * np.eye(d) for j in range(k)]
        pis = np.array([(labels == j).mean() for j in range(k)])
        pis = np.maximum(pis, 1e-6); pis /= pis.sum()
        prev_ll = -np.inf
        ll = None
        for _ in range(max_iter):
            logp = np.zeros((n, k))
            for j in range(k):
                sign, ld = np.linalg.slogdet(covs[j])
                inv = np.linalg.inv(covs[j])
                q = np.einsum('ni,ij,nj->n', X - mus[j], inv, X - mus[j])
                logp[:, j] = np.log(pis[j]) - 0.5 * (d * np.log(2 * np.pi) + ld + q)
            ll = logsumexp(logp, 1).sum()
            if ll - prev_ll < tol:
                break
            prev_ll = ll
            R = np.exp(logp - logsumexp(logp, 1, keepdims=True))
            Nk = R.sum(0)
            pis = np.maximum(Nk / n, 1e-8); pis /= pis.sum()
            mus = (R.T @ X) / Nk[:, None]
            for j in range(k):
                Xc = X - mus[j]
                covs[j] = (R[:, j, None] * Xc).T @ Xc / Nk[j] + eps * np.eye(d)
        if best is None or ll > best[0]:
            best = (ll, R.argmax(1), mus.copy(), [c.copy() for c in covs], pis.copy())
    ll, labels, mus, covs, pis = best
    p = (k - 1) + k * d + k * d * (d + 1) / 2
    bic = -2 * ll + p * np.log(n)
    return {'labels': labels, 'll': ll, 'bic': bic, 'k': k}
