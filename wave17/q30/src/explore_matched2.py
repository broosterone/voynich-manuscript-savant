#!/usr/bin/env python3
"""EXPLORATORY variant: longer source reach (d <= 10) and rare words only."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import q30lib as Q  # noqa: E402

ROOT = HERE.parent
PROJ = ROOT.parents[1]
SEEDS = list(range(20261217, 20261237))
NLINES = 1189


def matched_score(lines, block=29, dmax=10, maxcount=5):
    rows = [Counter(l) for l in lines]
    freq = Counter(w for l in lines for w in l)
    n = len(lines)
    nb = (n + block - 1) // block
    blockD = [0.0] * nb
    for i in range(n):
        for t in lines[i]:
            if freq[t] > maxcount:
                continue
            for d in range(1, dmax + 1):
                if i - d < 0 or i + d >= n:
                    continue
                blockD[i // block] += rows[i - d].get(t, 0) - rows[i + d].get(t, 0)
    s = sum(blockD)
    q = sum(x * x for x in blockD)
    return s / q ** 0.5 if q > 0 else 0.0


def main():
    base = Q.load_lines(PROJ / "wave5/c7-ciphers/data/corpora/NAIBBE.txt")[:NLINES]
    print("NEG-NAIBBE", round(matched_score(base), 2))
    for fam in ("timm", "schwartz", "lfcut"):
        zs = []
        for s in SEEDS:
            lines = Q.load_lines(ROOT / "data/corpora" / f"{fam}_{s}.txt", NLINES)
            zs.append(matched_score(lines))
        det = sum(z >= 2.326 for z in zs)
        print(fam, det, "/", len(zs), "median", round(sorted(zs)[len(zs) // 2], 2),
              "range", round(min(zs), 2), round(max(zs), 2))


if __name__ == "__main__":
    main()
