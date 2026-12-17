#!/usr/bin/env python3
"""C7 cipher families: corpus loading and line-structure preparation.

Read-only sources (never modified):
  - ZL/IT sample lines: wave3/c4-battery/data/corpora_sample.json
    (the equal-size sample of the C4 battery; only its ZL/IT entries are read)
  - Latin: wave2/e1-bounds/data/latin_pg218.txt (Gutenberg #218, Caesar)

The Latin word sequence is rewrapped to the ZL word-count line lengths
(the design already used as a sensitivity check in wave2/e1-bounds). Every
cipher family encodes the same Latin word sequence with the same line
structure, so within-line and across-break statistics are comparable.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

WS = Path("/home/one/.openclaw/workspace")
PROJ = WS / "projects" / "voynich-assault-2026-12-16"
C4_SAMPLE = PROJ / "wave3" / "c4-battery" / "data" / "corpora_sample.json"
LATIN_TXT = PROJ / "wave2" / "e1-bounds" / "data" / "latin_pg218.txt"


def prose_words(line):
    """Same normalisation as wave3/c4-battery/src/build_corpora.py."""
    s = unicodedata.normalize("NFD", line)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z]+", " ", s)
    return s.split()


def load_reference_lines():
    with open(C4_SAMPLE, encoding="utf-8") as fh:
        d = json.load(fh)
    return {k: d[k] for k in ("ZL", "IT")}


def zl_line_lengths(zl_lines):
    return [len(ln) for ln in zl_lines]


def load_latin_words():
    words = []
    with open(LATIN_TXT, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            words.extend(prose_words(raw))
    return words


def rewrap(words, lengths):
    """Cut a word sequence into lines with the given (cycled) word counts."""
    out, i, j = [], 0, 0
    while i < len(words):
        n = lengths[j % len(lengths)]
        out.append(list(words[i:i + n]))
        i += n
        j += 1
    return [ln for ln in out if ln]
