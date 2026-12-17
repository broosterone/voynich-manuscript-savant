#!/usr/bin/env python3
"""Known-answer control: a monoalphabetic cipher with the same respacing.

Takes the calibration plaintext (Gellius), respaces it into 1-2 letter tokens
exactly like Naibbe (respacing 17/36), then substitutes each Latin letter by
a distinct random EVA letter.  No homophony, no table structure.  The solver
should recover this almost perfectly; if it cannot, a negative Naibbe result
says nothing about the method.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
WAVE1 = Path("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave1/c1-naibbe")
sys.path.insert(0, str(WAVE1 / "src"))
import naibbe  # noqa: E402

SEED = 20261217
DEV_FRACTION = 0.6


def main():
    lines = [l for l in (DATA / "latin_plain.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    n_dev = int(len(lines) * DEV_FRACTION)
    splits = {"dev": lines[:n_dev], "eval": lines[n_dev:]}
    rng = random.Random(SEED)
    alphabet = list("abcdefghijklmnopqrstuvwxyz")
    perm = alphabet[:]
    rng.shuffle(perm)
    sub = dict(zip(alphabet, perm))
    meta = {"seed": SEED, "substitution": sub, "splits": {}}
    for name, subset in splits.items():
        cipher, truth, truth_tokens = [], [], []
        for line in subset:
            cleaned = naibbe.clean_line(line)
            if len(cleaned) < 20:
                continue
            ngrams = naibbe.respace_plaintext(cleaned, rng, naibbe.RESPACING)
            toks = ["".join(sub[c] for c in tok) for tok in ngrams]
            cipher.append(" ".join(toks))
            truth.append("".join(ngrams))
            truth_tokens.append(ngrams)
        (DATA / f"mono_{name}_cipher.txt").write_text("\n".join(cipher) + "\n", encoding="utf-8")
        (DATA / f"mono_{name}_truth.txt").write_text("\n".join(truth) + "\n", encoding="utf-8")
        (DATA / f"mono_{name}_truth_tokens.json").write_text(json.dumps(truth_tokens), encoding="utf-8")
        meta["splits"][name] = {"lines": len(cipher),
                               "tokens": sum(len(t.split()) for t in cipher),
                               "letters": sum(len(t) for t in truth)}
    (DATA / "mono_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
