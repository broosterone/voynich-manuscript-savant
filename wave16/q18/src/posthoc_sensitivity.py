"""Q18 post-hoc sensitivity checks (NOT pre-registered, clearly labelled).

1. Within-page E~W1 confound: E adjusted by the pooled within-page slope on the
   first-line width W1, then the same permutation test.
2. Mantel-Haenszel odds ratio (strata = line) for p/f after vs under, with a
   page-level bootstrap CI.
3. Same MH OR for t vs k (descriptive: is the shift specific to p/f?).
"""
import sys
import re
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from q18lib import CORP, Design, load_lines, make_pairs

SEED = 20261216
CLEAN = re.compile(r"^[a-z]+$")


def line_widths_and_glyphs(pairs):
    W1, glyphs = [], []
    for prev, l in pairs:
        st = []
        for ti, tok in enumerate(l["tokens"]):
            if ti > 0 and CLEAN.match(tok):
                pos = [(ci, ch) for ci, ch in enumerate(tok) if ch in "ktpf"
                       and not (ci > 0 and tok[ci - 1] == "c" and ci + 1 < len(tok) and tok[ci + 1] == "h")]
                if len(pos) == 1:
                    st.append(pos[0][1])
        if st:
            W1.append(sum(len(t) for t in l["tokens"]) + len(l["tokens"]) - 1)
            glyphs.extend(st)
    return np.asarray(W1, dtype=float), np.asarray(glyphs)


def perm_test(design, E, m=1.0, B=4999, seed=SEED):
    rng = np.random.default_rng(seed)
    s_obs = design.score(E, m)
    ge, tot = 0, 0
    while tot < B:
        b = min(2000, B - tot)
        Emat = design.permuted_endpoints(rng, b, E_alt=E)
        s = design.scores_many(Emat, m)
        ge += int(np.sum(s >= s_obs))
        tot += b
    return {"S": round(s_obs, 3), "p": (1 + ge) / (1 + tot), "B": tot}


def mh_tables(design, gmask):
    """Per page: list of (a,b,c,d,n) 2x2 tables, after vs under, dead zone dropped."""
    tables = {}
    for l in range(design.n_lines):
        sel = design.lid == l
        o = design.o[sel]
        g = gmask[sel]
        d = o - design.E[l]
        after = d >= 1
        under = d <= -1
        a = int(np.sum(g & after)); b = int(np.sum((~g) & after))
        c = int(np.sum(g & under)); dd = int(np.sum((~g) & under))
        n = a + b + c + dd
        if n == 0 or (a + b) == 0 or (c + dd) == 0:
            continue
        tables.setdefault(int(design.page_of_line[l]), []).append((a, b, c, dd, n))
    return tables


def mh_or(tables):
    num = den = 0.0
    for tlist in tables.values():
        for (a, b, c, d, n) in tlist:
            num += a * d / n
            den += b * c / n
    return num / den if den > 0 else np.nan


def mh_boot(tables, B=2000, seed=SEED):
    rng = np.random.default_rng(seed)
    keys = list(tables.keys())
    vals = []
    for _ in range(B):
        draw = rng.integers(0, len(keys), size=len(keys))
        num = den = 0.0
        for j in draw:
            for (a, b, c, d, n) in tables[keys[j]]:
                num += a * d / n
                den += b * c / n
        vals.append(num / den if den > 0 else np.nan)
    return np.nanpercentile(vals, [2.5, 97.5])


out = {}
for fname, name in [("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")]:
    lines = load_lines(CORP / fname, name)
    pairs = make_pairs(lines)
    d = Design(pairs)
    W1, glyphs = line_widths_and_glyphs(pairs)
    assert len(W1) == d.n_lines and len(glyphs) == d.n_sites
    E = d.E
    Wd = W1.copy()
    for pg in np.unique(d.page_of_line):
        idx = d.page_of_line == pg
        Wd[idx] -= W1[idx].mean()
    b = float(np.sum((E - np.array([E[d.page_of_line == pg].mean() for pg in d.page_of_line])) * Wd) / np.sum(Wd * Wd))
    Eadj = E - b * Wd
    r = {"within_page_slope_b": b,
         "primary": perm_test(d, E, B=4999),
         "adjusted": perm_test(d, Eadj, B=4999)}
    gpf = d.g > 0.5
    tab_pf = mh_tables(d, gpf)
    r["MH_OR_pf"] = {"OR": mh_or(tab_pf), "CI": list(mh_boot(tab_pf)), "tables": int(sum(len(v) for v in tab_pf.values()))}
    gt = glyphs == "t"
    tab_t = mh_tables(d, gt)
    r["MH_OR_t"] = {"OR": mh_or(tab_t), "CI": list(mh_boot(tab_t))}
    # composition by zone
    zone = np.where(d.o - E[d.lid] >= 1, "after", np.where(d.o - E[d.lid] <= -1, "under", "dead"))
    comp = {}
    for z in ["under", "dead", "after"]:
        sub = zone == z
        comp[z] = {"n": int(sub.sum()),
                   "k": int(np.sum(sub & (glyphs == "k"))),
                   "t": int(np.sum(sub & (glyphs == "t"))),
                   "p": int(np.sum(sub & (glyphs == "p"))),
                   "f": int(np.sum(sub & (glyphs == "f")))}
        n_kt = comp[z]["k"] + comp[z]["t"]
        comp[z]["t_share_kt"] = comp[z]["t"] / n_kt if n_kt else None
        n = comp[z]["n"]
        comp[z]["pf_share"] = (comp[z]["p"] + comp[z]["f"]) / n if n else None
    r["composition"] = comp
    out[name] = r
    print(name, r, flush=True)

import json
with open(Path(__file__).resolve().parent.parent / "data" / "posthoc.json", "w") as fh:
    json.dump(out, fh, indent=1)
