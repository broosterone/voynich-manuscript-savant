#!/usr/bin/env python3
"""Supplementary descriptive checks (not pre-registered; clearly labelled)."""
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LM_TEXT = ROOT / "data" / "latin_lm.txt"
LATIN_STREAM = "".join(c for line in LM_TEXT.read_text(encoding="utf-8").splitlines()
                       for c in line.lower() if "a" <= c <= "z")
UNI = Counter(LATIN_STREAM)
N = sum(UNI.values())
letters = sorted(UNI)
weights = [UNI[c] / N for c in letters]

out = {}
for name in ("manuscript", "null"):
    d = ROOT / "results" / name
    tl = json.loads((d / "token_letters.json").read_text())
    lens = [len(t) for t in tl]
    rng = random.Random(20261216)
    # chance floor for M2: random tokens of the same lengths, Latin unigram
    floor = np.mean(["".join(rng.choices(letters, weights=weights, k=L)) in LATIN_STREAM for L in lens])
    rest = json.loads((d / "restarts.json").read_text())
    confident = [{a for a, p in r["top_prob"].items() if p > 0.9} for r in rest]
    disagree = 0
    for a in rest[0]["top_letter"]:
        cs = [r["top_letter"][a] for r in rest if a in confident[rest.index(r)]]
        if len(cs) >= 2 and len(set(cs)) > 1:
            disagree += 1
    out[name] = {
        "M2_chance_floor_same_lengths": float(floor),
        "restart_scores_in_order": [r["score"] for r in rest],
        "confident_atoms_gt0.9": [len(c) for c in confident],
        "atoms_confident_in_2plus_restarts_with_different_letter": disagree,
        "decoded_letter_freq_top": Counter("".join(tl)).most_common(8),
    }
(ROOT / "results" / "supplementary.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
