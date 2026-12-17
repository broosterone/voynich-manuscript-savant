#!/usr/bin/env python3
"""EXPLORATORY follow-up to Experiment 2 (not pre-registered).

Three calibrations of the PMI ranking are compared:
  (a) pooled count-matched null: shuffled-corpus pairs with the same count n;
  (b) Poisson/independence null: n_xy ~ Poisson(E), E = n_x n_y / N;
  (c) pair-specific within-line permutation null: for each observed pair, the
      distribution of its count over 499 within-line shuffles (matches both
      marginals and the within-line burstiness that (a) and (b) ignore).
(a) answers 'is this pair unusual among pairs of the same count', (b) 'is it
independent', (c) 'is it adjacent more often than this line structure allows'.
Writes data/exp2b_null.json.
"""
import json
from collections import Counter, defaultdict

import numpy as np

from b8lib import load_corpus
from exp2 import pair_list, shuffle_lines, MIN_WORD, MIN_PAIR

SEED = 20261216
NPERM = 499
CORPORA = ["ZL", "IT", "LATIN", "TIMM", "NAIBBE"]


def table_with_counts(lines):
    tok = Counter()
    for line in lines:
        tok.update(line)
    words = {w for w, n in tok.items() if n >= MIN_WORD}
    pc = Counter(p for p in pair_list(lines) if p[0] in words and p[1] in words)
    pc = Counter({p: n for p, n in pc.items() if n >= MIN_PAIR})
    N = sum(pc.values())
    mx, my = Counter(), Counter()
    for (x, y), n in pc.items():
        mx[x] += n
        my[y] += n
    return {p: (n, float(np.log2(N * n / (mx[p[0]] * my[p[1]]))), mx[p[0]] * my[p[1]] / N)
            for p, n in pc.items()}


def poisson_sf(k, mu):
    if k <= 0:
        return 1.0
    term = np.exp(-mu)
    cdf = term
    for j in range(1, k):
        term *= mu / j
        cdf += term
    return float(max(0.0, 1.0 - cdf))


def pair_perm_null(lines, targets, nperm=NPERM, seed=SEED):
    rng = np.random.RandomState(seed)
    target = list(targets)
    hits = {p: np.zeros(nperm, dtype=np.int64) for p in target}
    for t in range(nperm):
        sh = [list(rng.permutation(line)) for line in lines]
        pc = Counter(p for p in pair_list(sh) if p in hits)
        for p, n in pc.items():
            hits[p][t] = n
    return hits


def dominant_share(lines, pair):
    c = Counter()
    for line in lines:
        for i in range(1, len(line)):
            if (line[i - 1], line[i]) == pair:
                if i + 1 < len(line):
                    c[line[i + 1]] += 1
                if i - 2 >= 0:
                    c[line[i - 2]] += 1
    n = sum(c.values())
    return (max(c.values()) / n) if n else 0.0


def analyze(name, lines):
    obs = table_with_counts(lines)
    sh_lines = shuffle_lines(lines, SEED)
    sh = table_with_counts(sh_lines)
    by_count = defaultdict(list)
    for p, (n, pmi, E) in sh.items():
        by_count[n].append(pmi)
    hits = pair_perm_null(lines, obs.keys())
    rows = []
    for (x, y), (n, pmi, E) in obs.items():
        arr = np.array(by_count.get(n, []))
        p_pool = (1 + int(np.sum(arr >= pmi))) / (1 + len(arr)) if len(arr) >= 5 else None
        hp = hits[(x, y)]
        p_perm = (1 + int(np.sum(hp >= n))) / (1 + NPERM)
        rows.append({"x": x, "y": y, "n": n, "pmi": pmi, "expected": E,
                     "p_pool": p_pool, "p_poisson": poisson_sf(n, E), "p_perm": p_perm,
                     "perm_mean": float(hp.mean())})
    rows.sort(key=lambda r: -r["pmi"])
    top = rows[:50]
    sh_top = sorted(sh.items(), key=lambda kv: -kv[1][1])[:50]
    sh_shares = [dominant_share(sh_lines, p) for p, _ in sh_top]
    obs_shares = [dominant_share(lines, (r["x"], r["y"])) for r in top]
    m = len(rows)
    return {
        "n_pairs": m,
        "top50": top,
        "n_top50_p_pool_lt_0.05": int(sum(1 for r in top if r["p_pool"] is not None and r["p_pool"] < 0.05)),
        "n_top50_p_perm_lt_0.05": int(sum(1 for r in top if r["p_perm"] < 0.05)),
        "n_top50_p_perm_bonf": int(sum(1 for r in top if r["p_perm"] < 0.05 / max(1, m))),
        "n_pairs_p_perm_bonf": int(sum(1 for r in rows if r["p_perm"] < 0.05 / max(1, m))),
        "n_top50_p_poisson_bonf": int(sum(1 for r in top if r["p_poisson"] < 0.05 / max(1, m))),
        "top50_pmi_median": float(np.median([r["pmi"] for r in top])) if top else None,
        "top50_dom_share_median": float(np.median(obs_shares)) if obs_shares else None,
        "shuffled_top50_dom_share_median": float(np.median(sh_shares)) if sh_shares else None,
    }


if __name__ == "__main__":
    out = {}
    for name in CORPORA:
        res = analyze(name, load_corpus(name))
        out[name] = res
        print(f"{name}: pairs={res['n_pairs']} top50 sig: pool={res['n_top50_p_pool_lt_0.05']} "
              f"perm={res['n_top50_p_perm_lt_0.05']} perm-bonf={res['n_top50_p_perm_bonf']} "
              f"poisson-bonf={res['n_top50_p_poisson_bonf']} | all perm-bonf={res['n_pairs_p_perm_bonf']} "
              f"| dom-share med={res['top50_dom_share_median']} (shuffled {res['shuffled_top50_dom_share_median']})",
              flush=True)
        for r in res["top50"][:8]:
            print(f"   {r['x']:>10s} {r['y']:<10s} n={r['n']:>3d} E={r['expected']:5.2f} pmi={r['pmi']:5.2f} "
                  f"p_pool={'' if r['p_pool'] is None else round(r['p_pool'],3)} "
                  f"p_perm={r['p_perm']:.3f} p_pois={r['p_poisson']:.1e}", flush=True)
        with open("data/exp2b_null.json", "w") as fh:
            json.dump(out, fh, indent=1)
    print("done")
