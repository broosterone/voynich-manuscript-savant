"""Q18 post-hoc: concentration of the primary score across lines."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from q18lib import CORP, Design, load_lines, make_pairs

for fname, name in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")]:
    lines = load_lines(CORP / fname, name)
    d = Design(make_pairs(lines))
    E = d.E
    c = d.code(E[d.lid], 1.0)
    s1 = np.bincount(d.lid, weights=c, minlength=d.n_lines)
    s2 = np.bincount(d.lid, weights=c * d.g, minlength=d.n_lines)
    contrib = s2 - s1 * d.G / d.N
    total = contrib.sum()
    order = np.argsort(-contrib)
    top10 = contrib[order[:10]].sum()
    print(name, "total", round(total, 2), "top10 share", round(top10 / total, 3),
          "n positive lines", int((contrib > 0).sum()), "of", d.n_lines,
          "n contrast lines", int((np.abs(contrib) > 0).sum()))
    # jackknife removing the 5 largest lines
    keep = np.ones(d.n_lines, bool)
    keep[order[:5]] = False
    print("  total without top5", round(contrib[keep].sum(), 2),
          "positive-line share", round(float((contrib[keep] > 0).sum() / keep.sum()), 3))
