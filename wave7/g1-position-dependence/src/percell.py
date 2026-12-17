"""Per-cell CMI residuals: bias-corrected MI of each position-class pair.

For each cell of the position pair table, the plug-in MI is compared with its
mean under within-cell permutation of the right word (99 permutations).
Writes data/percell_cmi.csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from g1lib import Corpus, POSITIONS, load_lines, mi  # noqa: E402
from analyze import cell_bounds, pair_arrays  # noqa: E402

DATA = HERE.parent / "data"


def percell(corpus, min_n=5, k=5, nperm=99, seed=7):
    rng = np.random.default_rng(seed)
    pool = corpus.pool_table(k)
    X, Y, C, *_ = pair_arrays(corpus, corpus.concat, min_n, pool)
    order, bounds, ncell = cell_bounds(C)
    obs = {c: mi(X[C == c], Y[C == c]) for c in range(ncell) if (C == c).any()}
    null = {c: [] for c in obs}
    for _ in range(nperm):
        Yp = Y.copy()
        for c in obs:
            seg = order[bounds[c]:bounds[c + 1]]
            vals = Yp[seg].copy()
            rng.shuffle(vals)
            Yp[seg] = vals
        for c in obs:
            null[c].append(mi(X[C == c], Yp[C == c]))
    n = len(C)
    rows = []
    for c in obs:
        m = int((C == c).sum())
        mu = float(np.mean(null[c]))
        rows.append({"corpus": corpus.name, "pos_i": POSITIONS[c // 5],
                     "pos_j": POSITIONS[c % 5], "n": m, "mi_obs": obs[c],
                     "mi_null_mean": mu, "delta": obs[c] - mu,
                     "weighted_delta": m / n * (obs[c] - mu)})
    return rows


def main():
    rows = []
    for name, f in [("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"),
                    ("LATIN", "latin_pg218.txt")]:
        c = Corpus(load_lines(DATA / f, name), name)
        rows += percell(c)
    with open(DATA / "percell_cmi.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    for r in rows:
        print(r["corpus"], r["pos_i"], r["pos_j"], r["n"],
              round(r["delta"], 4), round(r["weighted_delta"], 4))


if __name__ == "__main__":
    main()
