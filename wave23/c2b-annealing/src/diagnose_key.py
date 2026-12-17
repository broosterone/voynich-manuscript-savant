#!/usr/bin/env python3
"""Development-only diagnostics of a solved key (uses truth).

Reports token accuracy overall and by true token length, and the effect of
collapsing runs of equal letters inside a token (a glyph split into several
atoms decodes to a repeated letter).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lm import CharLM, ALPHABET  # noqa: E402
from cipher import Corpus, load_tokens, load_truth, load_truth_tokens  # noqa: E402
from metrics import evaluate, token_accuracy, token_letters_from_stream, decoded_lines  # noqa: E402


def collapse(s):
    out = []
    for c in s:
        if not out or out[-1] != c:
            out.append(c)
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cipher", required=True)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--truth-tokens", required=True)
    ap.add_argument("--key", required=True)
    ap.add_argument("--merges", type=int, required=True)
    args = ap.parse_args()

    corpus = Corpus(load_tokens(args.cipher), args.merges)
    key = np.load(args.key)
    truth = load_truth(args.truth)
    tt = load_truth_tokens(args.truth_tokens)
    letters, _ = corpus.letter_stream(key)
    tl = token_letters_from_stream(corpus, letters)
    print("token accuracy      :", round(token_accuracy(tl, tt), 4))
    print("char accuracy       :", round(evaluate(decoded_lines(corpus, letters), truth), 4))
    print("token acc (collapse):", round(token_accuracy([collapse(x) for x in tl], tt), 4))
    for L in (1, 2):
        idx = [i for i, t in enumerate(tt) if len(t) == L]
        print(f"  by true length {L}  : n={len(idx)} acc={token_accuracy([tl[i] for i in idx], [tt[i] for i in idx]):.4f}")
    print("decoded length dist :", dict(Counter(len(x) for x in tl).most_common()))
    print("true length dist    :", dict(Counter(len(x) for x in tt).most_common()))


if __name__ == "__main__":
    main()
