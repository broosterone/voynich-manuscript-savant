#!/usr/bin/env python3
"""Q61 part B - power extrapolation of the stance test.

Design calculation (not a manuscript statistic): with the real label-unit matrix, how
does the max-unit test behave as the stance sample grows? Units are refiltered (>= 5
carriers) inside each subsample, as in the Codex tester. Minority share 0.3, injected
unit carried by 40% of the minority and 5% of the majority.
Scenario (a) registered: k pages, all mixed. Scenario (b) supplementary: 40% of pages
mixed (the rate Codex observed), uniform pages carry one stance only.
"""
import json, sys
import numpy as np
import analyze as A

rng = np.random.default_rng(20261219)
E = [e for e in json.load(open("data/labels_rings.json")) if e["readable"] and e["ring"] != "centre"]
pages = np.array([e["page"] for e in E])
X, voc = A.build(E)


def trial(n, k, mixed_share, T=100):
    det = 0
    for _ in range(T):
        ps = rng.choice(sorted(set(pages)), size=k, replace=False)
        idx = np.where(np.isin(pages, ps))[0]
        mixed = rng.choice(ps, size=max(1, int(round(mixed_share * k))), replace=False) if mixed_share < 1 else ps
        yy = np.empty(len(idx))
        for p in ps:
            i = pages[idx] == p
            yy[i] = (rng.random(i.sum()) < 0.3).astype(float) if p in mixed else 1.0
        take = rng.choice(len(idx), size=min(n, len(idx)), replace=False)
        Xb = X[idx][take]; yy = yy[take]; pg = pages[idx][take]
        g = Xb.sum(0) >= 5
        if g.sum() == 0 or len(set(yy)) < 2:
            continue
        Xb = Xb[:, g]
        col = (rng.random(len(yy)) < np.where(yy == 1, 0.40, 0.05)).astype(float)
        Xa = np.hstack([Xb, col[:, None]])
        det += A.proba(A.stat_max, Xa, yy, pg, 300, rng)[0] < 0.025
    return det / T


res = {"registered_all_mixed": {}, "supplementary_40pct_mixed": {}}
for n, k in ((27, 2), (54, 5), (130, 12), (290, 12)):
    res["registered_all_mixed"][f"n{n}_k{k}"] = trial(n, k, 1.0)
for k in (5, 12):
    res["supplementary_40pct_mixed"][f"k{k}"] = trial(290, k, 0.4)
json.dump(res, open("data/stance_power.json", "w"), indent=1)
print(json.dumps(res, indent=1))
