#!/usr/bin/env python3
"""EXPLORATORY (post-hoc, after the pre-registered results): a single-source
directed repeat detector matched to whole-word self-citation.

For each occurrence of word t at line i and d in 1..3:
  a = occurrences of t in line i-d, b = occurrences in line i+d
  D = (a - b)
Blocks of 29 lines: Z = sum(D) / sqrt(sum(D^2)), threshold 2.326 (same convention).
No marginal correction: this is a probe of copy topology, not a final test.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import q30lib as Q  # noqa: E402

ROOT = HERE.parent
PROJ = ROOT.parents[1]
SEEDS = list(range(20261217, 20261237))
NLINES = 1189


def matched_score(lines, block=29):
    from collections import Counter
    rows = [Counter(l) for l in lines]
    n = len(lines)
    nb = (n + block - 1) // block
    blockD = [0.0] * nb
    for i in range(n):
        for t in lines[i]:
            for d in (1, 2, 3):
                if i - d < 0 or i + d >= n:
                    continue
                blockD[i // block] += rows[i - d].get(t, 0) - rows[i + d].get(t, 0)
    s = sum(blockD)
    q = sum(x * x for x in blockD)
    return s / q ** 0.5 if q > 0 else 0.0


def main():
    base = Q.load_lines(PROJ / "wave5/c7-ciphers/data/corpora/NAIBBE.txt")[:NLINES]
    res = {"NEG-NAIBBE": [matched_score(base)]}
    for fam in ("timm", "schwartz", "lfcut"):
        zs = []
        for s in SEEDS:
            lines = Q.load_lines(ROOT / "data/corpora" / f"{fam}_{s}.txt", NLINES)
            zs.append(matched_score(lines))
        res[fam] = zs
    out = {}
    for k, zs in res.items():
        det = sum(z >= 2.326 for z in zs)
        out[k] = {"n": len(zs), "detected": det,
                  "median_z": sorted(zs)[len(zs) // 2],
                  "z": [round(z, 2) for z in zs]}
        print(k, out[k]["detected"], "/", len(zs), "median", round(out[k]["median_z"], 2))
    json.dump(out, open(ROOT / "data/explore_matched.json", "w"), indent=1)


if __name__ == "__main__":
    main()
