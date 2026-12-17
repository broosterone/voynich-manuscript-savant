#!/usr/bin/env python3
"""Experiment A: class-resolution calibration of the BCH cipher.

C in {1,2,3,4,6,8,12,16,24}, h = 1, MAIN (continuous context).
Writes ../data/exp_a.json.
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
C_GRID = [1, 2, 3, 4, 6, 8, 12, 16, 24]


def main():
    lines = m5lib.load_lines(LATIN)
    words = m5lib.context_words(lines, cross_lines=True)
    order = m5lib.rank_letters(words)
    plain = m5lib.letters_to_glyphs(lines)
    base = m5lib.s_dep(plain, n_perm=999)
    h1, h2p = m5lib.h2([w for ln in plain for w in ln])
    f7b_p = m5lib.position_nmi(plain)
    out = {"n_words": sum(len(ln) for ln in lines), "n_lines": len(lines),
           "alphabet": len(m5lib.following_counts(words)), "rank_order": order,
           "plain": {"S_dep": base, "h1": h1, "h2": h2p, "F7b": f7b_p},
           "grid": []}
    print(f"plain Latin S_dep={base['delta']:.4f} h2={h2p:.4f} F7b={f7b_p['NMI']:.4f}")
    for C in C_GRID:
        cmap = m5lib.class_map(order, C)
        cell = lambda p, q: (p, cmap[q])  # noqa: E731
        book, K = m5lib.build_codebook(words, cell, h=1)
        rng = np.random.default_rng(m5lib.SEED)
        enc = m5lib.encode(words, cell, book, rng)
        dep = m5lib.s_dep(enc, n_perm=999)
        hh1, hh2 = m5lib.h2([w for ln in enc for w in ln])
        f7 = m5lib.position_nmi(enc)
        rec = {"C": C, "K": K, "cells": len(book), "S_dep": dep, "h1": hh1, "h2": hh2,
               "F7b": f7}
        out["grid"].append(rec)
        print(f"C={C:2d} K={K:4d} S_dep={dep['delta']:.4f} p={dep['p']:.3f} "
              f"h2={hh2:.4f} F7b={f7['NMI']:.4f}")
    with open(os.path.join(DATA, "exp_a.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
