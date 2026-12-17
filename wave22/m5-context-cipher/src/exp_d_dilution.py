#!/usr/bin/env python3
"""Experiment D: homophony dilution of the BCH cipher.

C in {2, 24}, h in {1, 2, 4, 8}, 3 seeds. Writes ../data/exp_d_dilution.json.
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
C_LIST = [2]  # deviation: only configurations with K <= 400 (cost grows as K^2)
H_LIST = [1, 2, 4, 8]
SEEDS = [m5lib.SEED + r for r in range(3)]


def main():
    lines = m5lib.load_lines(LATIN)
    words = m5lib.context_words(lines, cross_lines=True)
    order = m5lib.rank_letters(words)
    out = {"grid": []}
    for C in C_LIST:
        cmap = m5lib.class_map(order, C)
        cell = lambda p, q: (p, cmap[q])  # noqa: E731
        for h in H_LIST:
            book, K = m5lib.build_codebook(words, cell, h=h)
            vals = []
            for seed in SEEDS:
                rng = np.random.default_rng(seed)
                enc = m5lib.encode(words, cell, book, rng)
                dep = m5lib.s_dep(enc, n_perm=999)
                hh1, hh2 = m5lib.h2([w for ln in enc for w in ln])
                f7 = m5lib.position_nmi(enc)
                out["grid"].append({"C": C, "h": h, "K": K, "seed": seed,
                                    "S_dep": dep["delta"], "p": dep["p"],
                                    "h2": hh2, "F7b": f7["NMI"]})
                vals.append(dep["delta"])
            print(f"C={C:2d} h={h} K={K:4d} S_dep mean={np.mean(vals):.4f} max={max(vals):.4f}")
    with open(os.path.join(DATA, "exp_d_dilution.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
