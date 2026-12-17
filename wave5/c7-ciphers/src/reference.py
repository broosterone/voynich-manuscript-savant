#!/usr/bin/env python3
"""Reference values on ZL/IT and the Latin control, before pre-registration.

Purpose: (a) implementation check - my metric code must reproduce the
published C4 values on the same input lines; (b) calibrate the language-
independent position scheme F7b, whose ZL value is needed for the matching
thresholds. No ciphertext is generated here.

Writes data/reference.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import corpus
import metrics

OUT = HERE.parent / "data" / "reference.json"

C4_PUBLISHED = {  # wave3/c4-battery REPORT.md, primary equal-size matrix
    "ZL": {"h2": 2.225, "mi_within": 0.173, "mi_break": 0.013, "pos_suffix": 0.0142},
    "IT": {"h2": 2.231, "mi_within": 0.157, "mi_break": 0.004, "pos_suffix": 0.0158},
}


def main():
    ref_lines = corpus.load_reference_lines()
    lengths = corpus.zl_line_lengths(ref_lines["ZL"])
    latin_words = corpus.load_latin_words()
    latin_lines = corpus.rewrap(latin_words, lengths)
    out = {"latin_words": len(latin_words), "latin_lines": len(latin_lines),
           "zl_length_seq": {"n": len(lengths), "mean": sum(lengths) / len(lengths)}}
    for cid in ("ZL", "IT"):
        r = metrics.compute(ref_lines[cid], "eva")
        out[cid] = r
        pub = C4_PUBLISHED[cid]
        out[cid]["c4_published"] = pub
        out[cid]["c4_check"] = {
            "h2": r["h2"] - pub["h2"],
            "mi_within": r["mi_within"]["Delta"] - pub["mi_within"],
            "mi_break": r["mi_break"]["Delta"] - pub["mi_break"],
            "pos_suffix": r["pos_suffix"]["NMI"] - pub["pos_suffix"],
        }
    out["LATIN_rewrapped"] = metrics.compute(latin_lines, "letters")
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    for cid in ("ZL", "IT"):
        r = out[cid]
        print(cid, "h2=%.4f mi_w=%.4f mi_b=%.4f pos_s=%.4f pos_lg=%.4f" % (
            r["h2"], r["mi_within"]["Delta"], r["mi_break"]["Delta"],
            r["pos_suffix"]["NMI"], r["pos_lastglyph"]["NMI"]))
        print("  C4 deviations:", {k: round(v, 4) for k, v in r["c4_check"].items()})
    r = out["LATIN_rewrapped"]
    print("LATIN", "h2=%.4f mi_w=%.4f mi_b=%.4f pos_s=%.4f pos_lg=%.4f" % (
        r["h2"], r["mi_within"]["Delta"], r["mi_break"]["Delta"],
        r["pos_suffix"]["NMI"], r["pos_lastglyph"]["NMI"]))


if __name__ == "__main__":
    main()
