"""Page-order statistics for D3: S1 (C4-F5 across-break MI) and S2 (page-junction MI)."""
import numpy as np

GLYPHS = ('cth', 'ckh', 'cph', 'cfh', 'ch', 'sh')
SEED = 20261216


def split_glyphs(w):
    out, i = [], 0
    while i < len(w):
        for g in GLYPHS:
            if w.startswith(g, i):
                out.append(g)
                i += len(g)
                break
        else:
            out.append(w[i])
            i += 1
    return out


def mi(a, b, k):
    n = len(a)
    if n == 0:
        return float('nan')
    joint = np.bincount(a * k + b, minlength=k * k).reshape(k, k).astype(float) / n
    pa = joint.sum(1)
    pb = joint.sum(0)
    nz = joint > 0
    denom = pa[:, None] * pb[None, :]
    return float(np.sum(joint[nz] * np.log2(joint[nz] / denom[nz])))


def delta(a, b, k, nperm, rng):
    obs = mi(a, b, k)
    null = np.empty(nperm)
    for i in range(nperm):
        null[i] = mi(a, rng.permutation(b), k)
    return {'delta': obs - float(null.mean()), 'mi_obs': obs, 'null_mean': float(null.mean()),
            'null_sd': float(null.std()), 'n_pairs': int(len(a))}


def encode(xs):
    vocab = {}
    out = np.empty(len(xs), dtype=np.int64)
    for i, x in enumerate(xs):
        out[i] = vocab.setdefault(x, len(vocab))
    return out, max(len(vocab), 1)
