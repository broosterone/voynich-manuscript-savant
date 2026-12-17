"""H2 length control - main analysis.

For each corpus: word-identity level and glyph-boundary level (E1's S_dep),
conditioned on the lengths of the two adjacent words (coarse classes and exact
lengths), with a within-line shuffle null for Delta_MI and a matched
within-cell permutation null for Delta_CMI.

Usage: python3 analyze.py CORPUS [min_n] [draws_shuf] [draws_cell] [out.json]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from h2lib import (Corpus, cmi, entropy, length_class_ids, load_text_lines,  # noqa: E402
                   load_zl_it, mi, pvalue, shuffle_within_groups)

DATA = HERE.parent / "data"
SEED = 20261216


def build_corpora():
    out = {}
    out["ZL"] = Corpus(load_zl_it(DATA / "ZL3b-n.txt"), "ZL")
    out["IT"] = Corpus(load_zl_it(DATA / "IT2a-n.txt"), "IT")
    out["LATIN"] = Corpus(load_text_lines(DATA / "latin_pg218.txt"), "LATIN")
    ctrl = json.load(open(DATA / "controls_corpora.json"))
    for k in ("ITALIAN", "NAIBBE", "TIMM"):
        out[k] = Corpus([[t.lower() for t in line] for line in ctrl[k]], k)
    return out


def analyze(corp, min_n=5, draws_shuf=499, draws_cell=199, rng=None):
    x, y, lx, ly, a, b, pslot = corp.pair_arrays(min_n)
    X, Y = corp.pool[x], corp.pool[y]
    cx, cy = length_class_ids(lx), length_class_ids(ly)
    Cc = cx * 10 + cy                    # coarse class pair (4 x 4 cells)
    Ce = lx * 10 + ly                    # exact lengths, capped at 10 (10 x 10)
    res = {
        "corpus": corp.name, "min_n": int(min_n), "n_pairs": int(len(x)),
        "V_pooled": int(corp.V), "draws_shuf": int(draws_shuf), "draws_cell": int(draws_cell),
        "word": {"MI": mi(X, Y),
                 "CMI_coarse": cmi(X, Y, Cc), "CMI_exact": cmi(X, Y, Ce),
                 "H_X": entropy(X), "H_Y": entropy(Y)},
        "glyph": {"S_dep": mi(a, b),
                  "CMI_coarse": cmi(a, b, Cc), "CMI_exact": cmi(a, b, Ce),
                  "H_A": entropy(a), "H_B": entropy(b), "n_A": int(a.max()) + 1,
                  "n_B": int(b.max()) + 1},
        "length": {"I_LxLy_exact": mi(lx, ly), "I_LxLy_coarse": mi(cx, cy),
                   "H_Lx": entropy(lx), "H_Ly": entropy(ly),
                   "H_Lx_coarse": entropy(cx)},
    }
    # ---- pre-sort each CMI statistic by its cell id once (blocks contiguous)
    def presort3(v1, v2, c):
        so = np.argsort(c, kind="stable")
        return v1[so], v2[so], c[so]
    xs, ys, cc = presort3(X, Y, Cc)
    xE, yE, cE = presort3(X, Y, Ce)
    aE, bE, cE2 = presort3(a, b, Ce)
    aC, bC, cC2 = presort3(a, b, Cc)
    mi_sh, s_sh, il_sh = [], [], []
    cmi_wc, cmi_we, cmi_ge, cmi_gc = [], [], [], []
    slots = corp.clean_slots(min_n)
    vals = corp.slot_w[slots]
    groups = corp.slot_line[slots]
    t0 = time.time()
    for _ in range(draws_shuf):
        seq = corp.slot_w.copy()
        seq[slots] = shuffle_within_groups(rng, vals, groups)
        p = pslot
        mi_sh.append(mi(corp.pool[seq[p]], corp.pool[seq[p + 1]]))
        s_sh.append(mi(corp.last_glyph[seq[p]], corp.first_glyph[seq[p + 1]]))
        il_sh.append(mi(np.minimum(corp.wlen[seq[p]], 10),
                        np.minimum(corp.wlen[seq[p + 1]], 10)))
    for _ in range(draws_cell):
        cmi_wc.append(cmi(xs, shuffle_within_groups(rng, ys, cc), cc))
        cmi_we.append(cmi(xE, shuffle_within_groups(rng, yE, cE), cE))
        cmi_ge.append(cmi(aE, shuffle_within_groups(rng, bE, cE2), cE2))
        cmi_gc.append(cmi(aC, shuffle_within_groups(rng, bC, cC2), cC2))
    for key, obs, draws in (
            ("word", "MI", mi_sh), ("glyph", "S_dep", s_sh),
            ("length", "I_LxLy_exact", il_sh)):
        d = np.array(draws)
        res[key]["null_mean"] = float(d.mean())
        res[key]["Delta"] = float(res[key][obs] - d.mean())
        res[key]["p"] = pvalue(res[key][obs], d)
    for key, stat, draws in (
            ("word", "CMI_coarse", cmi_wc), ("word", "CMI_exact", cmi_we),
            ("glyph", "CMI_exact", cmi_ge), ("glyph", "CMI_coarse", cmi_gc)):
        d = np.array(draws)
        res[key][stat + "_null_mean"] = float(d.mean())
        res[key][stat + "_Delta"] = float(res[key][stat] - d.mean())
        res[key][stat + "_p"] = pvalue(res[key][stat], d)
    # shares (G1 definition): residual share r = Delta_CMI / Delta_MI
    for key, cmi_key in (("word", "CMI_coarse"), ("word", "CMI_exact"),
                         ("glyph", "CMI_exact"), ("glyph", "CMI_coarse")):
        dm = res[key]["Delta"]
        dc = res[key][cmi_key + "_Delta"]
        res[key][cmi_key + "_share_residual"] = float(dc / dm) if dm != 0 else None
        res[key][cmi_key + "_share_explained"] = float(1 - dc / dm) if dm != 0 else None
    res["seconds"] = round(time.time() - t0, 1)
    return res


if __name__ == "__main__":
    name = sys.argv[1]
    min_n = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    draws_shuf = int(sys.argv[3]) if len(sys.argv) > 3 else 499
    draws_cell = int(sys.argv[4]) if len(sys.argv) > 4 else 199
    out = sys.argv[5] if len(sys.argv) > 5 else str(DATA / ("res_%s_%d.json" % (name, min_n)))
    rng = np.random.default_rng(SEED)
    corp = build_corpora()[name]
    res = analyze(corp, min_n, draws_shuf, draws_cell, rng)
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))
