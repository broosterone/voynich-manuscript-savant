#!/usr/bin/env python3
"""C7 cipher families: generate every corpus and compute the four metrics.

Writes data/corpora/*.txt, data/results.json and data/results_table.csv.
Every parameter is fixed in ../PRE-REGISTRATION.md.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ciphers
import corpus
import metrics

PROJ = corpus.PROJ
OUT = HERE.parent / "data"
CORP = OUT / "corpora"
SEED = 20261216

# verified implementations from earlier waves (read-only imports)
NAIBBE_SRC = PROJ / "wave1" / "c1-naibbe" / "src"
NAIBBE_TABLES = PROJ / "wave1" / "c1-naibbe" / "data" / "naibbe_tables.csv"
TIMM_SRC = PROJ / "wave2" / "e1-bounds" / "src"


def save(name, lines):
    with open(CORP / f"{name}.txt", "w", encoding="utf-8") as fh:
        for ln in lines:
            fh.write(" ".join(ln) + "\n")


def main():
    CORP.mkdir(parents=True, exist_ok=True)
    ref = corpus.load_reference_lines()
    lengths = corpus.zl_line_lengths(ref["ZL"])
    latin_words = corpus.load_latin_words()
    latin_lines = corpus.rewrap(latin_words, lengths)
    save("LATIN", latin_lines)

    corpora = {"LATIN": (latin_lines, "letters")}
    meta = {}

    out, m = ciphers.homophonic(latin_lines, SEED)
    corpora["HOM"] = (out, "letters"); meta["HOM"] = m; save("HOM", out)

    out, m = ciphers.nomenclator(latin_lines, SEED)
    corpora["NOM"] = (out, "letters"); meta["NOM"] = m; save("NOM", out)

    out, m = ciphers.vigenere(latin_lines)
    corpora["VIG"] = (out, "letters"); meta["VIG"] = m; save("VIG", out)

    out, m = ciphers.transposition(latin_lines)
    corpora["TRANS"] = (out, "letters"); meta["TRANS"] = m; save("TRANS", out)

    sys.path.insert(0, str(NAIBBE_SRC))
    import naibbe
    glyph_map = naibbe.load_glyph_table(str(NAIBBE_TABLES))
    plain = [" ".join(ln) for ln in latin_lines]
    report, cipher_lines, plain_lines, dec_lines = naibbe.roundtrip(
        plain, glyph_map, SEED, use_78=True, respacing=naibbe.RESPACING)
    naibbe_lines = [ln.split() for ln in cipher_lines if ln.strip()]
    corpora["NAIBBE"] = ([ln for ln in naibbe_lines if ln], "eva")
    # align: empty lines are dropped by the filter above; keep only non-empty
    meta["NAIBBE"] = {k: report[k] for k in
                      ("tokens", "ambiguity_retries", "failed_lines", "unigrams", "bigrams")}
    save("NAIBBE", corpora["NAIBBE"][0])

    sys.path.insert(0, str(TIMM_SRC))
    import timm_schinner
    timm_lines = timm_schinner.generate(len(latin_words), SEED, lengths)
    timm_out = [[("".join(w)) for w in ln] for ln in timm_lines]
    corpora["TIMM"] = (timm_out, "eva")
    meta["TIMM"] = {"n_words": len(latin_words), "p_copy": 0.55, "p_mutate": 0.30, "p_new": 0.15}
    save("TIMM", timm_out)

    rugg_lines, m = ciphers.rugg(len(latin_words), SEED, lengths)
    corpora["RUGG"] = (rugg_lines, "eva"); meta["RUGG"] = m; save("RUGG", rugg_lines)

    results = {}
    for cid, (lines, kind) in corpora.items():
        results[cid] = metrics.compute(lines, kind)
        results[cid]["meta"] = meta.get(cid, {})

    # Voynich references with the same code
    for cid in ("ZL", "IT"):
        results[cid] = metrics.compute(ref[cid], "eva")

    # RUGG is EVA-like: recompute its suffix NMI with the EVA glyph rule
    # (the letters branch above already yields the same glyphs for its strings,
    # but the suffix scheme needs EVA glyphs - it is computed on the token text,
    # so it is identical; nothing to redo).

    with open(OUT / "results.json", "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=1, default=float)

    order = ["ZL", "IT", "LATIN", "HOM", "NOM", "VIG", "TRANS", "NAIBBE", "TIMM", "RUGG"]
    cols = ["h2", "mi_within", "mi_break", "pos_suffix", "pos_lastglyph"]
    with open(OUT / "results_table.csv", "w", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["corpus", "h2", "F4_mi_within", "F5_mi_break", "F7a_pos_suffix",
                    "F7b_pos_lastglyph", "N_words", "N_lines"])
        for cid in order:
            r = results[cid]
            w.writerow([cid, f"{r['h2']:.4f}", f"{r['mi_within']['Delta']:.4f}",
                        f"{r['mi_break']['Delta']:.4f}", f"{r['pos_suffix']['NMI']:.4f}",
                        f"{r['pos_lastglyph']['NMI']:.4f}", r["N_words"], r["N_lines"]])
    print("\n".join(open(OUT / "results_table.csv", encoding="utf-8").read().splitlines()))


if __name__ == "__main__":
    main()
