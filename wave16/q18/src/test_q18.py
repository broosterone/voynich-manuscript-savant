"""Unit checks for the Q18 statistic on toy data."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from q18lib import Design, p_value


def naive_score(d, E, m=1.0):
    tot = 0.0
    for l in range(d.n_lines):
        sel = d.lid == l
        o = d.o[sel]
        g = d.g[sel]
        c = np.where(o - E[l] >= m, 1.0, np.where(o - E[l] <= -m, -1.0, 0.0))
        if c.std() == 0 or g.std() == 0:
            continue
        tot += np.sum((c - c.mean()) * (g - g.mean()))
    return tot


def toy_pairs(n_pairs=30, seed=1):
    rng = np.random.default_rng(seed)
    pairs = []
    for _ in range(n_pairs):
        E = int(rng.integers(5, 30))
        toks = ["x"]
        for _ in range(int(rng.integers(3, 10))):
            toks.append(rng.choice(["k", "t", "p", "f"]))
        prev = {"width": E, "page_order": len(pairs) // 3}
        line = {"tokens": toks, "page_order": len(pairs) // 3}
        pairs.append((prev, line))
    return pairs


d = Design(toy_pairs())
E = d.E
s = d.score(E, 1.0)
sn = naive_score(d, E, 1.0)
print("score", s, "naive", sn, "match", abs(s - sn) < 1e-9)

rng = np.random.default_rng(2)
Emat = d.permuted_endpoints(rng, 5)
sm = d.scores_many(Emat, 1.0)
print("scores_many match", np.allclose(sm, [naive_score(d, Emat[b], 1.0) for b in range(5)]))
print("permutation preserves page multiset", all(
    sorted(Emat[b, d.page_of_line == pg]) == sorted(E[d.page_of_line == pg])
    for b in range(5) for pg in np.unique(d.page_of_line)))

# null calibration: no association -> p roughly uniform
ps = []
for r in range(40):
    g = rng.permutation(d.g)
    dd = Design(toy_pairs())
    dd.g = g
    dd.G = np.bincount(dd.lid, weights=g, minlength=dd.n_lines)
    s_obs = dd.score(dd.E, 1.0)
    Emat = dd.permuted_endpoints(rng, 499)
    ps.append(p_value(s_obs, dd.scores_many(Emat, 1.0))[0])
ps = np.array(ps)
print("null p mean", round(ps.mean(), 3), "share<=0.05", round((ps <= 0.05).mean(), 3))

# strong positive effect: p/f always after the endpoint
d2 = Design(toy_pairs())
g2 = np.where(d2.o - d2.E[d2.lid] >= 1, 1.0, 0.0)
d2.g = g2
d2.G = np.bincount(d2.lid, weights=g2, minlength=d2.n_lines)
Emat = d2.permuted_endpoints(rng, 999)
print("positive control p", p_value(d2.score(d2.E, 1.0), d2.scores_many(Emat, 1.0))[0])

# strong negative: p/f always before
g3 = np.where(d2.o - d2.E[d2.lid] <= -1, 1.0, 0.0)
d2.g = g3
d2.G = np.bincount(d2.lid, weights=g3, minlength=d2.n_lines)
print("negative control p", p_value(d2.score(d2.E, 1.0), d2.scores_many(Emat, 1.0))[0])
