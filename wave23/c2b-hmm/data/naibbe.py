#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Naibbe cipher: verbose homophonic substitution, encoder + decoder.

Specification source
--------------------
Greshko, Michael A. (2025). "The Naibbe cipher: a substitution cipher that
encrypts Latin and Italian as Voynich Manuscript-like ciphertext."
Cryptologia. https://doi.org/10.1080/01611194.2025.2566408

This file is a clean reimplementation of the author's published encoder
notebook (naibbe_v2.ipynb) and reference decryptor (decrypt_naibbe.py), from
https://github.com/greshko/naibbe-cipher (pinned commit 5145f52). Glyph
tables are the published references/naibbe_tables.csv (MIT-licensed,
Copyright (c) 2025 Michael A. Greshko).

Cipher summary
--------------
* Plaintext is normalized to a-z: diacritics stripped, ae/oe digraphs
  expanded, J->I, K->C, W->UU.
* Spaces are removed and the letter stream is randomly re-chunked into
  1- or 2-letter tokens (probability RESPACING/36 for a 1-letter token;
  default 17, i.e. 17/36 unigram, 19/36 bigram).
* A 1-letter token is written as one *unigram* glyph.
* A 2-letter token is written as a *prefix* glyph for letter 1 followed by
  a *suffix* glyph for letter 2.
* Which of six glyph tables (alpha, beta1, beta2, beta3, gamma1, gamma2) is
  used at each step is drawn from a weighted, shuffled card deck, producing
  homophony.  A 78-card deck has weights 28/14/11/11/7/7; a 52-card deck
  20/8/8/8/4/4.
* Optional ambiguity check: a bigram is rejected (and redrawn) if its
  concatenated glyphs equal a unigram glyph or admit another bigram reading.
* Output tokens are space-separated; the published "respaced" variant then
  deletes ~3% of spaces at random.

CLI
---
  python3 naibbe.py encrypt --input Latin.txt --outdir data --seed 20261216
  python3 naibbe.py decrypt --input data/naibbe_ciphertext.txt

The encrypt command writes <prefix>_ciphertext.txt,
<prefix>_plaintext_respaced.txt, <prefix>_decrypted.txt and
<prefix>_report.json, and verifies the round trip.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import sys
import unicodedata
from collections import defaultdict

TABLES = ["alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2"]
STATES = ["unigram", "prefix", "suffix"]
ALPHABET = list("abcdefghijklmnopqrstuvwxyz")

RESPACING = 17          # P(unigram token) = RESPACING/36
SPACE_REMOVAL_RATE = 0.03
MAX_BIGRAM_RETRIES = 10000

CARD_WEIGHTS = {
    False: {"alpha": 20, "beta1": 8, "beta2": 8, "beta3": 8, "gamma1": 4, "gamma2": 4},
    True:  {"alpha": 28, "beta1": 14, "beta2": 11, "beta3": 11, "gamma1": 7, "gamma2": 7},
}


# --------------------------------------------------------------------------
# Tables
# --------------------------------------------------------------------------
def load_glyph_table(path):
    """Read the published code,glyphs CSV into {code: glyph_string}."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {row["code"]: row["glyphs"] for row in csv.DictReader(f)}


def make_code_tables():
    """(state, letter) -> code name, for every table/state/letter."""
    return {
        t: {(s, L): f"{s}_{t}_{L}" for s in STATES for L in ALPHABET}
        for t in TABLES
    }


# --------------------------------------------------------------------------
# Plaintext handling
# --------------------------------------------------------------------------
def clean_line(text):
    """Greshko's normalization: NFD, strip marks, expand ligatures,
    keep letters only, uppercase then fold J->I, K->C, W->UU, lowercase."""
    normalized = unicodedata.normalize("NFD", text)
    no_diacritics = "".join(c for c in normalized if unicodedata.category(c) != "Mn")
    replacements = {
        "\u00e6": "ae", "\u00c6": "ae", "\u0153": "oe", "\u0152": "oe",
        "\u00f0": "d", "\u00d0": "d", "\u00fe": "th", "\u00de": "th",
        "\u0142": "l", "\u0141": "l", "\u00df": "ss",
        "\u00f8": "o", "\u00d8": "o",
    }
    replaced = "".join(replacements.get(c, c) for c in no_diacritics)
    cleaned = "".join(c for c in replaced if c.isalpha()).upper()
    cleaned = cleaned.replace("W", "UU").replace("J", "I").replace("K", "C")
    return cleaned.lower()


def respace_plaintext(text, rng, respacing=RESPACING):
    """Split a spaceless letter string into random 1- or 2-letter tokens."""
    text = text.lower().replace(" ", "")
    i = 0
    output = []
    while i < len(text):
        if i == len(text) - 1 or rng.random() < (respacing / 36):
            output.append(text[i])
            i += 1
        else:
            output.append(text[i:i + 2])
            i += 2
    return output


# --------------------------------------------------------------------------
# Deck
# --------------------------------------------------------------------------
def create_card_deck(rng, use_78=False):
    weights = CARD_WEIGHTS[use_78]
    deck = []
    for table, count in weights.items():
        deck.extend([table] * count)
    rng.shuffle(deck)
    return deck


# --------------------------------------------------------------------------
# Encoder
# --------------------------------------------------------------------------
def build_ambiguity_structures(glyph_map):
    unigram_glyphs = {
        g for code, g in glyph_map.items() if code.startswith("unigram_")
    }
    bigram_catalog = defaultdict(set)
    for t1 in TABLES:
        for L1 in ALPHABET:
            p_code = f"prefix_{t1}_{L1}"
            p_glyph = glyph_map.get(p_code, p_code)
            for t2 in TABLES:
                for L2 in ALPHABET:
                    s_code = f"suffix_{t2}_{L2}"
                    s_glyph = glyph_map.get(s_code, s_code)
                    bigram_catalog[p_glyph + s_glyph].add((p_code, s_code))
    return unigram_glyphs, dict(bigram_catalog)


def encrypt_naibbe(plaintext_line, glyph_map, rng, use_78=True,
                   unambiguous=True, respacing=RESPACING,
                   max_bigram_retries=MAX_BIGRAM_RETRIES):
    """Encrypt one line.  Returns (tokens, stats, ngrams)."""
    code_tables = make_code_tables()
    unigram_glyphs, bigram_catalog = build_ambiguity_structures(glyph_map)
    ngrams = respace_plaintext(plaintext_line, rng, respacing)
    ciphertext = []
    deck = create_card_deck(rng, use_78)
    deck_index = 0
    stats = {"tokens": 0, "unigrams": 0, "bigrams": 0, "ambiguity_retries": 0,
             "deck_reshuffles": 0, "max_retry_hit": 0}

    def draw_table():
        nonlocal deck, deck_index
        if deck_index >= len(deck):
            deck = create_card_deck(rng, use_78)
            deck_index = 0
            stats["deck_reshuffles"] += 1
        table = deck[deck_index]
        deck_index += 1
        return table

    for token in ngrams:
        if len(token) == 1:
            table = draw_table()
            code = code_tables[table][("unigram", token)]
            ciphertext.append(glyph_map.get(code, code))
            stats["unigrams"] += 1
            continue

        letters = [token[0], token[1]]
        if unambiguous:
            accepted = False
            for _ in range(max_bigram_retries):
                table_prefix = draw_table()
                code_prefix = code_tables[table_prefix][("prefix", letters[0])]
                glyph_prefix = glyph_map.get(code_prefix, code_prefix)
                table_suffix = draw_table()
                code_suffix = code_tables[table_suffix][("suffix", letters[1])]
                glyph_suffix = glyph_map.get(code_suffix, code_suffix)
                combined = glyph_prefix + glyph_suffix

                if combined in unigram_glyphs:
                    stats["ambiguity_retries"] += 1
                    continue
                pairs = bigram_catalog.get(combined, set())
                if any(pair != (code_prefix, code_suffix) for pair in pairs):
                    stats["ambiguity_retries"] += 1
                    continue
                ciphertext.append(combined)
                accepted = True
                break
            if not accepted:
                stats["max_retry_hit"] += 1
                ciphertext.append(glyph_prefix + glyph_suffix)
        else:
            table_prefix = draw_table()
            code_prefix = code_tables[table_prefix][("prefix", letters[0])]
            glyph_prefix = glyph_map.get(code_prefix, code_prefix)
            table_suffix = draw_table()
            code_suffix = code_tables[table_suffix][("suffix", letters[1])]
            glyph_suffix = glyph_map.get(code_suffix, code_suffix)
            ciphertext.append(glyph_prefix + glyph_suffix)
        stats["bigrams"] += 1

    stats["tokens"] = len(ciphertext)
    return ciphertext, stats, ngrams


def respace_line(line, rng, drop_rate=SPACE_REMOVAL_RATE):
    """Published 'respaced' output: randomly delete a fraction of spaces."""
    if drop_rate <= 0:
        return line.strip()
    if drop_rate >= 1:
        return line.replace(" ", "")
    tokens = line.strip().split()
    if len(tokens) < 2:
        return line.strip()
    out = tokens[0]
    for tok in tokens[1:]:
        out += tok if rng.random() < drop_rate else " " + tok
    return out


# --------------------------------------------------------------------------
# Decoder (mirrors the published decrypt_naibbe.py, basic mode)
# --------------------------------------------------------------------------
def build_reverse_mappings(glyph_map):
    unigram_map, prefix_map, suffix_map = {}, {}, {}
    for code, glyph in glyph_map.items():
        if code.startswith("unigram_"):
            unigram_map[glyph] = code.split("_")[-1]
        elif code.startswith("prefix_"):
            prefix_map[glyph] = code.split("_")[-1]
        elif code.startswith("suffix_"):
            suffix_map[glyph] = code.split("_")[-1]
    return unigram_map, prefix_map, suffix_map, set(glyph_map.values())


def _uniq(seq):
    return list(dict.fromkeys(seq))


def decrypt_token(token, unigram_map, prefix_map, suffix_map, all_word_types,
                  basic=True, compound=True):
    unigram = unigram_map.get(token)
    bigram_options = []
    for i in range(1, len(token)):
        pre, suf = token[:i], token[i:]
        if pre in prefix_map and suf in suffix_map:
            bigram_options.append(prefix_map[pre] + suffix_map[suf])
    bigram_options = _uniq(bigram_options)

    if basic:
        if unigram:
            return unigram
        if bigram_options:
            if len(bigram_options) == 1:
                return bigram_options[0]
            return "(" + "|".join(bigram_options) + ")"
        if compound:
            return decrypt_compound(token, unigram_map, prefix_map, suffix_map,
                                    all_word_types, basic)
        return "[?]"
    possibilities = []
    if unigram:
        possibilities.append(unigram)
    possibilities.extend(bigram_options)
    if not possibilities:
        if compound:
            return decrypt_compound(token, unigram_map, prefix_map, suffix_map,
                                    all_word_types, basic)
        return "[?]"
    if len(possibilities) == 1:
        return possibilities[0]
    return "(" + "|".join(_uniq(possibilities)) + ")"


def decrypt_compound(token, unigram_map, prefix_map, suffix_map, all_word_types,
                     basic=True):
    candidates = []
    for i in range(1, len(token)):
        left, right = token[:i], token[i:]
        left_dec = (decrypt_token(left, unigram_map, prefix_map, suffix_map,
                                  all_word_types, basic, compound=False)
                    if left in all_word_types else "[?]")
        right_dec = (decrypt_token(right, unigram_map, prefix_map, suffix_map,
                                   all_word_types, basic, compound=False)
                     if right in all_word_types else "[?]")
        if "[?]" not in (left_dec, right_dec):
            candidates.append((left_dec + " " + right_dec, abs(len(left) - len(right))))
    if not candidates:
        return "[?]"
    candidates.sort(key=lambda x: x[1])
    best = candidates[0][0] + "*"
    others = [c[0] for c in candidates[1:]]
    return best if not others else "(" + "|".join([best] + others) + ")"


def decrypt_line(line, unigram_map, prefix_map, suffix_map, all_word_types,
                 basic=True):
    return " ".join(
        decrypt_token(t, unigram_map, prefix_map, suffix_map, all_word_types, basic)
        for t in line.strip().split()
    )


# --------------------------------------------------------------------------
# Round trip
# --------------------------------------------------------------------------
def roundtrip(lines, glyph_map, seed, use_78=True, respacing=RESPACING):
    rng = random.Random(seed)
    u, p, s, w = build_reverse_mappings(glyph_map)
    all_stats = {"ambiguity_retries": 0, "max_retry_hit": 0,
                 "deck_reshuffles": 0, "unigrams": 0, "bigrams": 0}
    cipher_lines, plain_lines, decrypted_lines = [], [], []
    failures = []
    total_tokens = 0
    ambiguous_tokens = 0
    for idx, line in enumerate(lines):
        cleaned = clean_line(line)
        if not cleaned:
            cipher_lines.append("")
            plain_lines.append("")
            decrypted_lines.append("")
            continue
        tokens, stats, ngrams = encrypt_naibbe(cleaned, glyph_map, rng, use_78=use_78,
                                              unambiguous=True, respacing=respacing)
        for k in all_stats:
            all_stats[k] += stats[k]
        readings = []
        bad = 0
        for t in tokens:
            r = decrypt_token(t, u, p, s, w, basic=True, compound=False)
            if len(r) not in (1, 2) or not r.isalpha():
                bad += 1
            readings.append(r)
        recovered = "".join(readings)
        target = "".join(ngrams)  # == cleaned text, by construction
        total_tokens += len(tokens)
        ambiguous_tokens += bad
        if recovered != target:
            failures.append({"line": idx, "expected_chars": len(target),
                             "recovered_chars": len(recovered),
                             "bad_tokens": bad})
        cipher_lines.append(" ".join(tokens))
        plain_lines.append(" ".join(ngrams))
        decrypted_lines.append(recovered)
    return {
        "seed": seed,
        "use_78_card_deck": use_78,
        "respacing": respacing,
        "lines": len([l for l in lines if clean_line(l)]),
        "tokens": total_tokens,
        "ambiguity_retries": all_stats["ambiguity_retries"],
        "max_retry_hit": all_stats["max_retry_hit"],
        "deck_reshuffles": all_stats["deck_reshuffles"],
        "unigrams": all_stats["unigrams"],
        "bigrams": all_stats["bigrams"],
        "ambiguous_or_bad_tokens": ambiguous_tokens,
        "failed_lines": len(failures),
        "failures": failures[:20],
    }, cipher_lines, plain_lines, decrypted_lines


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    enc = sub.add_parser("encrypt", help="encrypt a text file and verify round trip")
    enc.add_argument("--input", required=True)
    enc.add_argument("--table", default="data/naibbe_tables.csv")
    enc.add_argument("--outdir", default="data")
    enc.add_argument("--prefix", default="naibbe")
    enc.add_argument("--seed", type=int, default=20261216)
    enc.add_argument("--use-52", action="store_true", help="52-card deck instead of 78")
    enc.add_argument("--respacing", type=int, default=RESPACING)

    dec = sub.add_parser("decrypt", help="decrypt a tokenized ciphertext file")
    dec.add_argument("--input", required=True)
    dec.add_argument("--table", default="data/naibbe_tables.csv")

    args = ap.parse_args(argv)
    glyph_map = load_glyph_table(args.table)

    if args.cmd == "decrypt":
        u, p, s, w = build_reverse_mappings(glyph_map)
        with open(args.input, encoding="utf-8") as f:
            for line in f:
                print(decrypt_line(line, u, p, s, w))
        return 0

    with open(args.input, encoding="utf-8") as f:
        lines = f.read().splitlines()
    report, cipher_lines, plain_lines, decrypted_lines = roundtrip(
        lines, glyph_map, args.seed, use_78=not args.use_52,
        respacing=args.respacing)

    os.makedirs(args.outdir, exist_ok=True)
    def path(suffix):
        return os.path.join(args.outdir, f"{args.prefix}_{suffix}")
    with open(path("ciphertext.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(cipher_lines) + "\n")
    with open(path("plaintext_respaced.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(plain_lines) + "\n")
    with open(path("decrypted.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(decrypted_lines) + "\n")
    with open(path("report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    return 0 if report["failed_lines"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
