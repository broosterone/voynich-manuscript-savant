"""Per-member covered-vs-clear odds ratios with a page-level bootstrap (descriptive)."""
import json
import sys

sys.path.insert(0, 'src')
import numpy as np
from q17lib import FAMILY, attach_counts, build_sites, load_rows

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
rng = np.random.default_rng(20261216)
out = {}
for name, fn in [('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')]:
    ds = attach_counts(build_sites(load_rows(f'{DATA}/{fn}', name)))
    pages = sorted({d['page'] for d in ds})
    idx = {p: i for i, p in enumerate(pages)}
    C = np.zeros((len(pages), 2, 4))
    for d in ds:
        C[idx[d['page']], 0] += d['n0']
        C[idx[d['page']], 1] += d['n1']
    def ors(M):
        tot = M.sum(axis=0)  # 2x4
        res = []
        for j in range(4):
            r0, r1 = tot[0].sum() - tot[0, j], tot[1].sum() - tot[1, j]
            res.append((tot[1, j] * r0) / max(1e-9, tot[0, j] * r1))
        return res
    point = ors(C)
    B = 2000
    draws = np.array([ors(C[rng.integers(0, len(pages), len(pages))]) for _ in range(B)])
    out[name] = {FAMILY[j]: dict(or_=round(float(point[j]), 3),
                                lo=round(float(np.percentile(draws[:, j], 2.5)), 3),
                                hi=round(float(np.percentile(draws[:, j], 97.5)), 3)) for j in range(4)}
    print(name, out[name])
json.dump(out, open('data/member_odds.json', 'w'), indent=1)
