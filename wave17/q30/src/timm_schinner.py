#!/usr/bin/env python3
"""Stylised Timm/Schinner-style self-citation text generator.

This is NOT the authors' published code or an exact reimplementation of
Timm & Schinner's algorithm. It is a documented, reproducible caricature of
the published idea: a text written by copying earlier words and mutating
them, so that vocabulary is closed and locally self-referential.

Process (per word position):
  * 0.55 copy: pick a source word (70% from the last 300 words, else from the
    whole text) and copy it; with probability 0.25 mutate the copy once;
  * 0.30 mutate: take the previous word and mutate it once;
  * 0.15 new: build a new word from an EVA-like onset/nucleus/coda grammar.
Lines break according to a supplied line-length distribution; every 8th line
starts a paragraph. Line-initial words get a gallows glyph with probability
0.30 (0.80 at paragraph start).

Mutation = substitute one glyph from a look-alike set, insert a random glyph,
or delete one glyph (uniform choice among the applicable operations).
"""
from __future__ import annotations

import argparse
import random

from vstats import split_glyphs

INVENTORY = ["a", "c", "d", "e", "f", "g", "h", "i", "k", "l", "m", "n", "o", "p",
             "q", "r", "s", "t", "x", "y", "ch", "sh", "cth", "ckh", "cph", "cfh"]
CONFUSION = {
    "a": ["o"], "o": ["a"], "c": ["e"], "e": ["c"], "k": ["t"], "t": ["k"],
    "ch": ["sh", "c"], "sh": ["ch", "s"], "s": ["sh"], "r": ["s"], "s2": [],
    "cth": ["ch"], "ckh": ["ch"], "cph": ["ch"], "cfh": ["ch"],
    "n": ["m"], "m": ["n"], "d": ["o"], "y": ["o"], "q": ["d"],
}
ONSETS = ["", "d", "qo", "o", "y", "s", "ch", "sh", "k", "t", "p", "f", "c", "l", "r"]
NUCLEI = ["a", "o", "e", "i", "ai", "oi", "ee", "y"]
CODAS = ["", "n", "r", "l", "y", "m", "in", "dy", "s", "iin"]
GALLOWS = ["t", "k", "p", "f"]


def new_word(rng):
    parts = []
    for _ in range(rng.choice([1, 1, 1, 2])):
        parts.append(rng.choice(ONSETS) + rng.choice(NUCLEI) + rng.choice(CODAS))
    w = split_glyphs("".join(parts))
    return w if w else ["o"]


def mutate(rng, word):
    w = list(word)
    op = rng.random()
    if op < 0.50 and w:
        i = rng.randrange(len(w))
        w[i] = rng.choice(CONFUSION.get(w[i], [w[i]]))
    elif op < 0.75:
        w.insert(rng.randrange(len(w) + 1), rng.choice(INVENTORY))
    elif len(w) > 1:
        del w[rng.randrange(len(w))]
    return w


def generate(n_words, seed, line_lengths):
    rng = random.Random(seed)
    words = []
    recent = []
    out_lines = []
    cur = []
    target = None
    li = 0
    while len(words) < n_words:
        if target is None:
            target = max(1, line_lengths[li % len(line_lengths)])
            li += 1
        r = rng.random()
        if words and r < 0.55:
            src = rng.choice(recent) if (recent and rng.random() < 0.7) else rng.choice(words)
            w = list(src)
            if rng.random() < 0.25:
                w = mutate(rng, w)
        elif words and r < 0.85:
            w = mutate(rng, words[-1])
        else:
            w = new_word(rng)
        if not w:
            w = new_word(rng)
        words.append(w)
        recent.append(w)
        if len(recent) > 300:
            recent.pop(0)
        cur.append(w)
        if len(cur) >= target:
            out_lines.append(cur)
            cur = []
            target = None
    if cur:
        out_lines.append(cur)
    # gallows decoration at line starts
    for j, line in enumerate(out_lines):
        if not line:
            continue
        p = 0.80 if j % 8 == 0 else 0.30
        if rng.random() < p:
            line[0] = [rng.choice(GALLOWS)] + line[0]
    return out_lines


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n-words", type=int, default=38000)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--line-lengths", required=True,
                    help="file with one integer line length per line")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    with open(args.line_lengths, encoding="utf-8") as f:
        lengths = [int(x) for x in f.read().split()]
    lines = generate(args.n_words, args.seed, lengths)
    with open(args.out, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(" ".join("".join(w) for w in line) + "\n")
    print(f"wrote {sum(len(l) for l in lines)} words in {len(lines)} lines to {args.out}")


if __name__ == "__main__":
    main()
