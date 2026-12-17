#!/usr/bin/env python3
"""Generate the Q30 generator corpora (Timm caricature, Schwartz, LF-CUT).

Usage: python3 src/run_generators.py <family> <first_seed_index> <count>
Writes data/corpora/<family>_<seed>.txt (EVA strings, one line per line).
"""
from __future__ import annotations

import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vstats  # noqa: E402
import schwartz  # noqa: E402
import timm_schinner  # noqa: E402

ROOT = HERE.parent
PROJ = ROOT.parents[1]
ZL_TOKENS = PROJ / "wave1/b1-corpus/data/tokens_zl.jsonl"
OUT = ROOT / "data/corpora"
SEEDS = list(range(20261217, 20261237))
NLINES = 1189


def write_corpus(name, lines):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"{name}.txt", "w", encoding="utf-8") as f:
        for line in lines:
            f.write(" ".join("".join(w) for w in line) + "\n")


def lf_cut(lex_items, cum_weights, widths, seed):
    rng = random.Random(seed)
    out = []
    for width in widths:
        line, cur = [], 0
        while True:
            word = rng.choices(lex_items, cum_weights=cum_weights, k=1)[0]
            add = len(word) + (1 if line else 0)
            if cur + add > width:
                break
            line.append(word)
            cur += add
        out.append([list(w) for w in line])
    return out


def main():
    family, first, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    zl = vstats.load_tokens_jsonl(ZL_TOKENS)
    line_lengths = [len(l) for l in zl]
    seeds = SEEDS[first:first + count]
    if family == "timm":
        for s in seeds:
            lines = timm_schinner.generate(sum(line_lengths), s, line_lengths)
            write_corpus(f"timm_{s}", lines[:NLINES])
    elif family == "schwartz":
        model = schwartz.HabitModel(zl)
        for s in seeds:
            lines = schwartz.generate(model, sum(line_lengths), line_lengths, s,
                                      p_reuse=0.375, p_copy=0.15, e=0.20)
            write_corpus(f"schwartz_{s}", lines[:NLINES])
    elif family == "lfcut":
        words = ["".join(w) for line in zl for w in line]
        cnt = Counter(words)
        items = list(cnt)
        cum = np.cumsum([cnt[w] for w in items]).tolist()
        widths = [sum(len("".join(w)) + 1 for w in line) - 1 for line in zl][:NLINES]
        for s in seeds:
            write_corpus(f"lfcut_{s}", lf_cut(items, cum, widths, s))
    else:
        raise SystemExit(f"unknown family {family}")


if __name__ == "__main__":
    main()
