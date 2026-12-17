#!/usr/bin/env python3
"""Shared utilities for B8 neighbor structure (Voynich assault, wave 5).

Reads the read-only token sources and builds per-line token lists.
No file outside wave5/b8-neighbors/ is ever written.
"""
import json
import os
import re

PROJ = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16"
TOK = re.compile(r"^[a-z]+$")
GLYPHS = ["cth", "ckh", "cph", "cfh", "ch", "sh"]

SOURCES = {
    "ZL": ("jsonl", f"{PROJ}/wave1/b1-corpus/data/tokens_zl.jsonl"),
    "IT": ("jsonl", f"{PROJ}/wave1/b1-corpus/data/tokens_it.jsonl"),
    "LATIN": ("text", f"{PROJ}/wave2/e1-bounds/data/latin_pg218.txt"),
    "TIMM": ("text", f"{PROJ}/wave2/e1-bounds/data/timm_selfcitation.txt"),
    "NAIBBE": ("text", f"{PROJ}/wave2/e1-bounds/data/naibbe_ciphertext.txt"),
}


def clean(tokens):
    out = []
    for t in tokens:
        t = t.lower()
        if TOK.match(t):
            out.append(t)
    return out


def load_corpus(name):
    """Return list of lines (each a list of EVA tokens)."""
    kind, path = SOURCES[name]
    lines = []
    if kind == "jsonl":
        with open(path) as f:
            for line in f:
                rec = json.loads(line)
                toks = clean(rec["tokens"])
                if toks:
                    lines.append(toks)
    else:
        with open(path) as f:
            for line in f:
                toks = clean(line.split())
                if toks:
                    lines.append(toks)
    return lines


def glyph_units(word):
    """Greedy longest-match EVA glyph units."""
    units = []
    i = 0
    while i < len(word):
        for g in GLYPHS:
            if word.startswith(g, i):
                units.append(g)
                i += len(g)
                break
        else:
            units.append(word[i])
            i += 1
    return units


def suffix_class(word, n=2):
    """Last n glyph units, left-padded with '#'."""
    if word == "UNK":
        return "UNK"
    u = glyph_units(word)[-n:]
    while len(u) < n:
        u.insert(0, "#")
    return "".join(u)


def load_all(names):
    return {n: load_corpus(n) for n in names}
