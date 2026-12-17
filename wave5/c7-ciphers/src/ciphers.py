#!/usr/bin/env python3
"""C7 cipher families: implementations of HOM, NOM, VIG, TRANS, RUGG.

Parameters are fixed in ../PRE-REGISTRATION.md and are not tuned.
NAIBBE and TIMM are not reimplemented here: run_all.py imports the verified
implementations from wave1/c1-naibbe/src and wave2/e1-bounds/src.
"""
from __future__ import annotations

import random
from collections import Counter

ALPHA = "abcdefghijklmnopqrstuvwxyz"


# --------------------------------------------------------------------------
# 1. Homophonic substitution
# --------------------------------------------------------------------------
def _homophone_table(words, rng, n_total=64):
    freq = Counter(c for w in words for c in w)
    total = sum(freq.values())
    counts = {l: max(1, round(n_total * freq[l] / total)) for l in sorted(freq)}
    used = set()
    table = {}
    for l in sorted(counts):
        syms = []
        while len(syms) < counts[l]:
            L = rng.choice([1, 1, 2])
            s = "".join(rng.choice(ALPHA) for _ in range(L))
            if s[0] == "z" or s in used:
                continue
            used.add(s)
            syms.append(s)
        table[l] = syms
    return table, counts


def homophonic(lines, seed):
    rng = random.Random(seed)
    words = [w for ln in lines for w in ln]
    table, counts = _homophone_table(words, rng)
    out = []
    for ln in lines:
        ol = []
        for w in ln:
            ol.append("".join(rng.choice(table[c]) for c in w))
        out.append(ol)
    return out, {"homophones_per_letter": counts, "total": sum(counts.values())}


# --------------------------------------------------------------------------
# 2. Nomenclator
# --------------------------------------------------------------------------
def nomenclator(lines, seed, n_codes=40, p_code=0.8):
    rng = random.Random(seed)
    words = [w for ln in lines for w in ln]
    freq = Counter(words)
    top = [w for w, _ in freq.most_common(n_codes)]
    codes = {w: "zz" + ALPHA[i % 26] + ALPHA[i // 26] for i, w in enumerate(top)}
    table, counts = _homophone_table(words, rng)
    out = []
    for ln in lines:
        ol = []
        for w in ln:
            if w in codes and rng.random() < p_code:
                ol.append(codes[w])
            else:
                ol.append("".join(rng.choice(table[c]) for c in w))
        out.append(ol)
    return out, {"n_codes": len(codes), "p_code": p_code,
                 "top_coded": top[:10], "homophones_per_letter": counts}


# --------------------------------------------------------------------------
# 3. Polyalphabetic (Vigenere)
# --------------------------------------------------------------------------
def vigenere(lines, key="voynich"):
    ki = 0
    out = []
    for ln in lines:
        ol = []
        for w in ln:
            ow = []
            for c in w:
                if c in ALPHA:
                    shift = ord(key[ki % len(key)]) - 97
                    ow.append(chr((ord(c) - 97 + shift) % 26 + 97))
                    ki += 1
                else:
                    ow.append(c)
            ol.append("".join(ow))
        out.append(ol)
    return out, {"key": key}


# --------------------------------------------------------------------------
# 4. Transposition (columnar)
# --------------------------------------------------------------------------
def transposition(lines, width=7, key_order=(3, 0, 5, 1, 6, 2, 4)):
    lengths = [[len(w) for w in ln] for ln in lines]
    letters = "".join(w for ln in lines for w in ln)
    n = len(letters)
    pad = (-n) % width
    s = letters + "x" * pad
    rows = [s[i:i + width] for i in range(0, len(s), width)]
    stream = "".join("".join(r[j] for r in rows) for j in key_order)[:n]
    out, idx = [], 0
    for lens in lengths:
        ol = []
        for L in lens:
            ol.append(stream[idx:idx + L])
            idx += L
        out.append(ol)
    return out, {"width": width, "key_order": list(key_order)}


# --------------------------------------------------------------------------
# 5. Rugg-style grille caricature
# --------------------------------------------------------------------------
RUGG_ONSETS = ["", "d", "qo", "o", "y", "s", "ch", "sh", "k", "t", "p", "l"]
RUGG_NUC_CODA = ["a", "o", "e", "i", "ai", "oi", "ee", "y", "an", "or", "in", "al"]
RUGG_HOLES = [(0, 0), (0, 1), (1, 2), (2, 3), (3, 4)]


def rugg(n_words, seed, line_lengths):
    rng = random.Random(seed)
    n = 12
    table = [[RUGG_ONSETS[i] + RUGG_NUC_CODA[j] for j in range(n)] for i in range(n)]
    pos = [rng.randrange(n), rng.randrange(n)]
    lines, cur = [], []
    target = None
    li = 0
    made = 0
    while made < n_words:
        if target is None:
            target = max(1, line_lengths[li % len(line_lengths)])
            li += 1
        # read the grille
        w = []
        for di, dj in RUGG_HOLES:
            w.append(table[(pos[0] + di) % n][(pos[1] + dj) % n])
            if len(w) > 1 and rng.random() < 0.35:
                break
        cur.append("".join(w))
        made += 1
        if len(cur) >= target:
            lines.append(cur)
            cur = []
            target = None
        # move the grille
        if rng.random() < 0.7:
            pos = [pos[0], (pos[1] + 1) % n]
        else:
            pos = [rng.randrange(n), rng.randrange(n)]
    if cur:
        lines.append(cur)
    return lines, {"table": n, "holes": len(RUGG_HOLES), "p_step": 0.7,
                   "p_break": 0.35, "note": "caricature, not Rugg's tables or rules"}
