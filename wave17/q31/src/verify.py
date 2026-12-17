"""Q31 controls: exact-law sanity and stratum-level agreement with study 132."""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import q31  # noqa: E402

out = {}

# 1. Vandermonde: sum_x C(k,x) C(n-k,d-x) == C(n,d) for every small (n,k,d).
worst = 0.0
for n in range(0, 10):
    for k in range(0, n + 1):
        for d in range(0, n + 1):
            lo, w = q31.stratum_law(n, k, d)
            total = 0.0
            for i, x in enumerate(range(lo, lo + len(w))):
                total += math.comb(k, x) * math.comb(n - k, d - x)
            worst = max(worst, abs(total - math.comb(n, d)))
out["vandermonde_max_error"] = worst

# 2. Convolution vs direct enumeration of the product law for a random set.
rng = np.random.default_rng(20261217)
strata = []
for _ in range(4):
    n = int(rng.integers(3, 8))
    k = int(rng.integers(0, n + 1))
    d = int(rng.integers(0, n + 1))
    strata.append((n, k, d))
offset, dist = q31.convolve(strata)
direct = {0: 1.0}
for n, k, d in strata:
    nd = defaultdict(float)
    for x0, w0 in direct.items():
        for x in range(max(0, d - (n - k)), min(k, d) + 1):
            nd[x0 + x] += w0 * math.comb(k, x) * math.comb(n - k, d - x) / math.comb(n, d)
    direct = nd
err = max(abs(dist[i] - direct[offset + i]) for i in range(len(dist)))
out["enumeration_max_error"] = err

# 3. Conditional MLE against brute-force maximisation of the exact likelihood.
for cells in [(2, 3, 3, 2), (10, 5, 2, 1), (4, 0, 1, 6), (1, 6, 7, 2)]:
    off, dd = q31.convolve([(sum(cells), cells[2] + cells[3], cells[1] + cells[3])])
    got = q31.mle(dd, off, cells[3])
    grid = np.linspace(-10, 10, 200001)
    idx = np.arange(len(dd)) + off
    loglik = cells[3] * grid - np.log(np.exp(np.log(dd)[None, :] + np.outer(grid, idx)).sum(axis=1))
    best = float(np.exp(grid[int(np.argmax(loglik))]))
    out.setdefault("mle_tables", []).append(dict(cells=cells, got=got, bruteforce=best))

# 4. Per-stratum agreement with the upstream inventory.
raw = {e: q31.load(e, q31.MAIN_RE, "main") for e in ("IT", "ZL")}
raw["same"] = q31.same_rows(raw["IT"], raw["ZL"])
ours = {}
for e, rows in raw.items():
    t = defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        t[(r["page"], r["start"], r["tall"])][2 * (r["mid"] == "ee") + (r["end"] == "dy")] += 1
    ours[e] = t
agree = mismatch = 0
bad = []
with (ROOT / "data" / "upstream" / "middle_strata.csv").open() as fh:
    for row in csv.DictReader(fh):
        key = (row["page"], row["start"], row["tall"])
        up = [int(row[k]) for k in ("e_y", "e_dy", "ee_y", "ee_dy")]
        mine = ours[row["edition"]].get(key, [0, 0, 0, 0])
        if mine == up:
            agree += 1
        else:
            mismatch += 1
            bad.append(dict(edition=row["edition"], key=key, upstream=up, ours=mine))
out["strata_agreement"] = dict(agree=agree, mismatch=mismatch, examples=bad[:5])

(ROOT / "data" / "verify.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1)[:2000])

