#!/usr/bin/env python3
"""T01 extra (exploratory, post-hoc): a true stroke refinement.

I4 merges distinct EVA glyphs onto shared strokes (a, d, y, q all share o/e/i/l),
so it is not a refinement of the baseline inventory in the information sense.
I4b keeps a unique modifier unit per decomposed glyph (a -> o + a#, d -> o + d#,
y -> e + y#, q -> o + q#, m -> i + m#): every baseline glyph maps to a unique
sequence, so the alphabet grows instead of shrinking. Appends I4b results for
ZL and IT to ../data/t01_inventory.json and prints them.
"""
import json
import os

import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "t01_inventory.json")
RULES = {"a": ["o", "a#"], "d": ["o", "d#"], "y": ["e", "y#"],
         "q": ["o", "q#"], "m": ["i", "m#"]}


def main():
    with open(OUT) as fh:
        out = json.load(fh)
    for name in ("ZL", "IT"):
        recs = C.load_tokens(name)
        allowed = C.eva_allowed() | {"a#", "d#", "y#", "q#", "m#"}
        lines = C.token_lines(recs, lambda w: C.stroke_minimal(w, RULES), allowed, True, 1)
        r = C.sdep(lines, nperm=999)
        b = C.bootstrap_sdep(lines, r["null_mean"], draws=200)
        r["boot_ci99"] = b["ci99"]
        out[name + "_I4b"] = r
        print(name, "I4b", {k: r[k] for k in ("n_pairs", "alphabet", "delta", "norm", "p")},
              "CI", r["boot_ci99"], flush=True)
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
