#!/usr/bin/env python3
"""Descriptive EVA statistics for Naibbe ciphertext vs the Voynich Manuscript.

No decipherment claim: this only checks that the generated ciphertext sits in
the same gross statistical regime as the VM transcription.
"""
import math
import re
import sys
from collections import Counter

EVA_WORD = re.compile(r"^[a-z]+$")


def zl_tokens(path):
    """Extract EVA word tokens from a ZL-style IVTFF transcription."""
    toks = []
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^<[^>]*>\s*(.*)$", line)
        if not m:
            continue
        body = re.sub(r"<[^>]*>", "", m.group(1))
        for w in body.split("."):
            w = w.strip(",;:!?*'[](){}% ")
            if EVA_WORD.match(w):
                toks.append(w)
    return toks


def cipher_tokens(path):
    return [w for line in open(path, encoding="utf-8") for w in line.split() if w]


def h1(tokens):
    c = Counter("".join(tokens))
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values()), n, len(c)


def h2(tokens):
    """Average conditional entropy H(next char | prev char) within tokens."""
    pair, prev = Counter(), Counter()
    for w in tokens:
        for a, b in zip(w, w[1:]):
            pair[(a, b)] += 1
            prev[a] += 1
    tot = sum(pair.values())
    h = 0.0
    for (a, b), v in pair.items():
        h -= v / tot * math.log2(v / prev[a])
    return h


def summarize(name, tokens):
    H1, nchars, ntypes = h1(tokens)
    lens = [len(w) for w in tokens]
    print(f"{name:32s} tokens={len(tokens):6d} chars={nchars:7d} "
          f"H1={H1:.4f} H2cond={h2(tokens):.4f} "
          f"mean_len={sum(lens)/len(lens):.2f} max_len={max(lens)}")


if __name__ == "__main__":
    summarize("VM ZL3b (all text)", zl_tokens(sys.argv[1]))
    summarize("Naibbe: Caesar (this work)", cipher_tokens(sys.argv[2]))
    summarize("Naibbe: Pliny nathist (Greshko)", cipher_tokens(sys.argv[3]))
