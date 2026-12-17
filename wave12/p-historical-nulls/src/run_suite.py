#!/usr/bin/env python3
"""Run the historical-corpus null suite.

Every historical text is sampled to exactly the Voynich token count and scored
twice: primary = rewrapped to the Voynich line-length sequence, secondary =
the source's own line breaks.  The Voynich is scored on the full ZL text.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
sys.path.insert(0, str(HERE))
import corpus  # noqa: E402
import metrics  # noqa: E402

RAW = PROJ / "data" / "raw"
OUT = PROJ / "results"

# id: (language, title, author, date, [(file, start_regex), ...])
TEXTS = {
    "latin_augustine": ("Latin", "Confessiones", "Augustine of Hippo", "397-400",
                        [("gutenberg/pg33849.txt", r"^LIBER PRIMUS\.$")]),
    "latin_caesar": ("Latin", "De Bello Gallico I-VIII", "Julius Caesar", "58-49 BCE",
                     [("gutenberg/pg218.txt", r"^C\. IULI CAESARIS DE BELLO GALLICO COMMENTARIUS PRIMUS$"),
                      ("gutenberg/pg18837.txt", r"^L\. Domitio Ap\. Claudio consulibus")]),
    # Descartes (PG 23306) was dropped: 17,373 words after the start marker,
    # below the Voynich size; Sallust is the next qualifying Latin text.
    "latin_sallust": ("Latin", "Bellum Catilinarium et Jugurthinum", "Sallust", "41 BCE",
                      [("gutenberg/pg7402.txt", r"^BELLUM CATILINARIUM\.$")]),
    "italian_dante": ("Italian", "La Divina Commedia", "Dante Alighieri", "c. 1308-1321",
                      [("gutenberg/pg1000.txt", r"^Canto I$")]),
    "italian_ariosto": ("Italian", "Orlando Furioso", "Ludovico Ariosto", "1516/1532",
                        [("gutenberg/pg3747.txt", r"^CANTO PRIMO$")]),
    "italian_boccaccio": ("Italian", "Il Comento alla Divina Commedia, vol. 1", "Giovanni Boccaccio", "c. 1373",
                          [("gutenberg/pg21424.txt", r"^VITA DI DANTE$")]),
    "german_tucher": ("German", "Baumeisterbuch der Stadt Nürnberg", "Endres Tucher", "1464-1470",
                      [("gutenberg/pg48689.txt", r"^\[ij\^a\] Nachdem")]),
    "german_simplicissimus": ("German", "Der abenteuerliche Simplicissimus", "H. J. C. von Grimmelshausen", "1668",
                              [("gutenberg/pg55171.txt", r"^Das erste Buch$")]),
    "german_schelmuffsky": ("German", "Schelmuffskys Reisebeschreibung", "Christian Reuter", "1696",
                            [("gutenberg/pg22355.txt", r"^Christian Reuter:$")]),
    "czech_bible": ("Czech", "Bible kralická (Genesis-Leviticus)", "Kralice translators", "1579-1613",
                    [("wikisource/cs_bible_kralicka.txt", None)]),
    # cs_dalimil was dropped: the Wikisource page "Dalimil" is a modern novel
    # about the chronicler, not the medieval chronicle (documented in REPORT.md).
    "czech_labyrint": ("Czech", "Labyrint světa a ráj srdce", "Jan Amos Komenský", "1631",
                       [("wikisource/cs_komensky_labyrint.txt", r"^Když sem v tom věku byl")]),
}


def load_entry(entry):
    lines = []
    for rel, marker in entry:
        path = RAW / rel
        if rel.startswith("gutenberg/"):
            lines.extend(corpus.load_gutenberg(path, marker))
        else:
            lines.extend(corpus.load_plain(path, marker))
    return lines


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    zl = corpus.load_voynich()
    n = corpus.count(zl)
    lengths = [len(x) for x in zl]
    it = corpus.load_voynich(corpus.SHARED / "IT2a-n.txt")
    print(f"ZL tokens={n} lines={len(zl)}  IT tokens={corpus.count(it)}")

    res = {"meta": {"N_voy": n, "n_lines": len(zl), "seed": metrics.SEED,
                    "n_perm": metrics.NPERM},
           "voynich": {"ZL": metrics.compute(zl, metrics.split_eva),
                       "IT": metrics.compute(it, metrics.split_eva)},
           "historical": {}}

    for cid, (lang, title, author, date, entry) in TEXTS.items():
        lines = load_entry(entry)
        sample = corpus.take_n(lines, n)
        flat = [w for ln in sample for w in ln]
        rewrapped = corpus.rewrap(flat, lengths)
        print(f"{cid:24s} avail={corpus.count(lines):7d} used={len(flat):6d}")
        res["historical"][cid] = {
            "info": {"language": lang, "title": title, "author": author, "date": date,
                     "sources": [e[0] for e in entry], "available_tokens": corpus.count(lines)},
            "primary_rewrap": metrics.compute(rewrapped),
            "source_lines": metrics.compute(sample),
        }

    (OUT / "metrics.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")

    # long CSV
    cols = ["corpus", "variant", "N", "V", "h1", "h2", "H_word", "H_word_mm",
            "hapax_rate", "hapax_token_share", "mean_len",
            "mi_within_Delta", "mi_within_p", "edge_Delta", "edge_p",
            "pos_bigram_NMI", "pos_eva_NMI"]
    rows = []
    for cid, r in res["voynich"].items():
        rows.append((cid, "full", r))
    for cid, d in res["historical"].items():
        rows.append((cid, "rewrap", d["primary_rewrap"]))
        rows.append((cid, "source", d["source_lines"]))
    with open(OUT / "metrics.csv", "w", encoding="utf-8") as fh:
        fh.write(",".join(cols) + "\n")
        for cid, variant, r in rows:
            vals = [cid, variant, r["N"], r["V"], r["h1"], r["h2"], r["H_word"],
                    r["H_word_mm"], r["hapax_rate"], r["hapax_token_share"], r["mean_len"],
                    r["mi_within"].get("Delta"), r["mi_within"].get("p"),
                    r["edge"].get("Delta"), r["edge"].get("p"),
                    r["pos_bigram"]["NMI"], r["pos_eva"]["NMI"]]
            fh.write(",".join(v if isinstance(v, str) else f"{v:.6f}" for v in vals) + "\n")
    print("wrote", OUT / "metrics.json", "and", OUT / "metrics.csv")


if __name__ == "__main__":
    main()
