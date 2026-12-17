#!/usr/bin/env python3
"""Experiment C: simple homophonic baseline (context-free).

K in {24, 48, 64, 96, 128, 192, 256, 384}, 5 seeds. Writes ../data/exp_c_hom.json.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import m5lib  # noqa: E402

LATIN = os.path.join(ROOT, "wave2", "e1-bounds", "data", "latin_pg218.txt")
K_GRID = [24, 48, 64, 96, 128, 192, 256, 384]
SEEDS = [m5lib.SEED + r for r in range(5)]


def main():
    lines = m5lib.load_lines(LATIN)
    out = {"grid": [], "seeds": SEEDS}
    for K in K_GRID:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            enc, K_act, counts = m5lib.encode_homophonic(lines, rng, K)
            dep = m5lib.s_dep(enc, n_perm=999)
            hh1, hh2 = m5lib.h2([w for ln in enc for w in ln])
            f7 = m5lib.position_nmi(enc)
            out["grid"].append({"K_request": K, "K": K_act, "seed": seed,
                                "S_dep": dep["delta"], "p": dep["p"], "h2": hh2,
                                "F7b": f7["NMI"]})
        vals = [r["S_dep"] for r in out["grid"] if r["K_request"] == K]
        print(f"K={K:3d} Kact={K_act:3d} S_dep mean={np.mean(vals):.4f} "
              f"max={max(vals):.4f} h2={hh2:.3f}")
    with open(os.path.join(DATA, "exp_c_hom.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
