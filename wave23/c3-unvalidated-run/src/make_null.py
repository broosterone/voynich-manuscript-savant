#!/usr/bin/env python3
"""Build the shuffled-Voynich null: permute the characters inside every token.

Preserves line lengths, token lengths and the exact corpus character
multiset; destroys within-token structure. Seed fixed in PRE-REGISTRATION.md.
"""
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SEED = 20261216

rng = random.Random(SEED)
lines = (DATA / "ZL3b_tokens.txt").read_text(encoding="utf-8").splitlines()
out = []
for line in lines:
    toks = []
    for tok in line.split():
        chars = list(tok)
        rng.shuffle(chars)
        toks.append("".join(chars))
    out.append(" ".join(toks))
(DATA / "ZL3b_shuffled_tokens.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"shuffled null: {len(out)} lines written (seed {SEED})")
