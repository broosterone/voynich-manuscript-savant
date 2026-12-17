#!/usr/bin/env python3
"""Experiment E: controls and variants.

V-LINE (context bounded by line), V-WORD (context bounded by word), and the
shuffled-plaintext control, each at C in {2, 24}. Writes ../data/exp_e.json.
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


def measure(enc):
    dep = m5lib.s_dep(enc, n_perm=999)
    h1, h2 = m5lib.h2([w for ln in enc for w in ln])
    f7 = m5lib.position_nmi(enc)
    return {"S_dep": dep["delta"], "p": dep["p"], "obs": dep["obs"],
            "null_mean": dep["null_mean"], "h2": h2, "F7b": f7["NMI"]}


def run_ctx(words, C, seed=m5lib.SEED):
    order = m5lib.rank_letters(words)
    cmap = m5lib.class_map(order, C)
    cell = lambda p, q: (p, cmap[q])  # noqa: E731
    book, K = m5lib.build_codebook(words, cell, h=1)
    rng = np.random.default_rng(seed)
    enc = m5lib.encode(words, cell, book, rng)
    return enc, K


def main():
    lines = m5lib.load_lines(LATIN)
    out = {}
    # V-LINE
    wl = m5lib.context_words(lines, cross_lines=False)
    # V-WORD
    ww = m5lib.context_words_word_internal(lines)
    for name, words in (("V-LINE", wl), ("V-WORD", ww)):
        for C in (2, 24):
            enc, K = run_ctx(words, C)
            rec = measure(enc)
            rec.update({"K": K, "C": C})
            out[f"{name}_C{C}"] = rec
            print(name, "C", C, "K", K, "S_dep", round(rec["S_dep"], 4),
                  "h2", round(rec["h2"], 4), "F7b", round(rec["F7b"], 4))
    # shuffled plaintext
    for seed in [m5lib.SEED + r for r in range(3)]:
        rng = np.random.default_rng(seed)
        sh = m5lib.shuffle_within_lines(lines, rng)
        base = m5lib.s_dep(m5lib.letters_to_glyphs(sh), n_perm=999)
        ws = m5lib.context_words(sh, cross_lines=True)
        enc, K = run_ctx(ws, 24)
        rec = measure(enc)
        rec.update({"K": K, "seed": seed, "plain_S_dep": base["delta"],
                    "plain_p": base["p"]})
        out[f"SHUFFLED_C24_seed{seed}"] = rec
        print("SHUFFLED seed", seed, "plain S_dep", round(base["delta"], 4),
              "cipher S_dep", round(rec["S_dep"], 4), "h2", round(rec["h2"], 4))
    with open(os.path.join(DATA, "exp_e.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
