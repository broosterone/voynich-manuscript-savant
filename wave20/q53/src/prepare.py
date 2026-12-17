#!/usr/bin/env python3
"""Q53 - build the four language-model / plaintext inputs (fixed in PRE-REGISTRATION.md).

- LM training text: first 70% of the raw file (characters), written unchanged.
- Plaintext for matched controls: first 120,000 normalised letters of the last 30%.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
Q = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(Q, "data/codex"))
from commun import normaliser

PROJ = os.path.abspath(os.path.join(Q, "../.."))
TEXTS = dict(
    latin=os.path.join(PROJ, "wave2/e1-bounds/data/latin_pg218.txt"),
    italien=os.path.join(PROJ, "wave3/c4-battery/data/pg45334_raw.txt"),
)
for lg, path in TEXTS.items():
    t = open(path, encoding="utf-8", errors="ignore").read()
    cut = int(len(t) * 0.70)
    open(os.path.join(Q, "data", f"lm_train_{lg}.txt"), "w", encoding="utf-8").write(t[:cut])
    plain = normaliser(t)[-int(len(normaliser(t)) * 0.30):][:120000]
    open(os.path.join(Q, "data", f"plain_{lg}.txt"), "w", encoding="utf-8").write(plain)
    print(lg, "raw", len(t), "train", cut, "plain letters", len(plain))
