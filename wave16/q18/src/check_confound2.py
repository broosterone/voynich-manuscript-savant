import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from q18lib import CORP, Design, load_lines, make_pairs, sites_of

for fname, name in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")]:
    lines = load_lines(CORP / fname, name)
    pairs = make_pairs(lines)
    d = Design(pairs)
    W1 = np.array([sum(len(t) for t in l["tokens"]) + len(l["tokens"]) - 1 for p, l in pairs if sites_of(l["tokens"])])
    E = d.E
    Ed = E - np.array([E[d.page_of_line == pg].mean() for pg in d.page_of_line])
    Wd = W1 - np.array([W1[d.page_of_line == pg].mean() for pg in d.page_of_line])
    print(name, "within-page corr(E,W1) =", round(float(np.corrcoef(Ed, Wd)[0,1]), 4))
    # pages with >=2 lines: rank agreement
    from scipy.stats import spearmanr
    rs = []
    for pg in np.unique(d.page_of_line):
        idx = np.where(d.page_of_line == pg)[0]
        if len(idx) >= 3:
            rs.append(spearmanr(E[idx], W1[idx]).statistic)
    print("  pages>=3:", len(rs), "mean within-page Spearman", round(float(np.nanmean(rs)), 3) if rs else None)
    # distribution of pairs per page
    import collections
    c = collections.Counter(d.page_of_line)
    print("  pairs per page:", collections.Counter(c.values()))
