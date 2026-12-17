"""Q18 post-hoc: does the endpoint-following effect depend on the first tokens
of the paragraph line? Re-runs the primary permutation test excluding the first
1, 2, 3 tokens (post hoc, not pre-registered)."""
import sys
import re
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from q18lib import CORP, Design, load_lines, make_pairs, p_value

SEED = 20261216
CLEAN = re.compile(r"^[a-z]+$")
GAL = set("ktpf")


def sites_min(tokens, min_ti):
    out = []
    off = 0
    for ti, tok in enumerate(tokens):
        if ti >= min_ti and CLEAN.match(tok):
            pos = [(ci, ch) for ci, ch in enumerate(tok) if ch in GAL
                   and not (ci > 0 and tok[ci - 1] == "c" and ci + 1 < len(tok) and tok[ci + 1] == "h")]
            if len(pos) == 1:
                ci, ch = pos[0]
                out.append((ch, off + ci + 0.5))
        off += len(tok) + 1
    return out


def design_min(pairs, min_ti):
    offsets, is_pf, lid, widths, pages = [], [], [], [], []
    n = 0
    for prev, l in pairs:
        st = sites_min(l["tokens"], min_ti)
        if not st:
            continue
        for g, o in st:
            offsets.append(o)
            is_pf.append(1.0 if g in "pf" else 0.0)
            lid.append(n)
        widths.append(prev["width"])
        pages.append(l["page_order"])
        n += 1
    d = Design.__new__(Design)
    d.o = np.asarray(offsets, float)
    d.g = np.asarray(is_pf, float)
    d.lid = np.asarray(lid, int)
    d.E = np.asarray(widths, float)
    d.page_of_line = np.asarray(pages, int)
    d.n_lines = n
    d.n_sites = len(d.o)
    d.G = np.bincount(d.lid, weights=d.g, minlength=n)
    d.N = np.bincount(d.lid, minlength=n).astype(float)
    return d


def perm(d, B=4999):
    rng = np.random.default_rng(SEED)
    s_obs = d.score(d.E, 1.0)
    ge, tot = 0, 0
    while tot < B:
        b = min(2000, B - tot)
        s = d.scores_many(d.permuted_endpoints(rng, b), 1.0)
        ge += int(np.sum(s >= s_obs))
        tot += b
    return round(s_obs, 2), (1 + ge) / (1 + tot)


for fname, name in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")]:
    lines = load_lines(CORP / fname, name)
    pairs = make_pairs(lines)
    for mt in [1, 2, 3]:
        d = design_min(pairs, mt)
        print(name, "min token index", mt, "sites", d.n_sites, "lines", d.n_lines,
              "S,p =", perm(d), flush=True)
