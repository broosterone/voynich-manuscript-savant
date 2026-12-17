#!/usr/bin/env python3
"""E5: pipeline cross-check against wave5/c7-ciphers metrics (read-only).

Runs C7's own metrics.compute and this workstream's m5lib on the same corpora
(C7's LATIN.txt and the ZL sample lines) and records both. Known-answer control
P1 of ../PRE-REGISTRATION.md.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
C7 = os.path.join(ROOT, "wave5", "c7-ciphers", "src")
sys.path.insert(0, C7)
sys.path.insert(0, HERE)
import corpus  # noqa: E402
import metrics  # noqa: E402
import m5lib  # noqa: E402


def read_tokens(path):
    lines = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            ws = raw.split()
            if ws:
                lines.append(ws)
    return lines


def mine(lines, kind):
    glyphs = m5lib.eva_to_glyphs(lines) if kind == "eva" else m5lib.letters_to_glyphs(lines)
    h1, h2 = m5lib.h2([w for ln in glyphs for w in ln])
    dep = m5lib.s_dep(glyphs, n_perm=999)
    f7b = m5lib.position_nmi(glyphs, "lastglyph")
    out = {"h1": h1, "h2": h2, "F4": dep["delta"], "F4_obs": dep["obs"],
           "F4_null": dep["null_mean"], "F4_p": dep["p"], "F7b": f7b["NMI"]}
    if kind == "eva":
        f7a = m5lib.position_nmi(glyphs, "suffix", suffix_of=m5lib.suffix_class)
        out["F7a"] = f7a["NMI"]
    return out


def main():
    corpora = {}
    corpora["LATIN_c7rewrapped"] = (read_tokens(os.path.join(ROOT, "wave5", "c7-ciphers",
                                       "data", "corpora", "LATIN.txt")), "letters")
    corpora["ZL_sample"] = (corpus.load_reference_lines()["ZL"], "eva")
    res = {}
    for name, (lines, kind) in corpora.items():
        theirs = metrics.compute(lines, kind)
        ref = {"h2": theirs["h2"], "F4": theirs["mi_within"]["Delta"],
               "F4_obs": theirs["mi_within"]["obs"], "F4_null": theirs["mi_within"]["null_mean"],
               "F4_p": theirs["mi_within"]["p"], "F7b": theirs["pos_lastglyph"]["NMI"],
               "N_words": theirs["N_words"], "N_lines": theirs["N_lines"]}
        if kind == "eva":
            ref["F7a"] = theirs["pos_suffix"]["NMI"]
        minev = mine(lines, kind)
        diffs = {k: minev[k] - ref[k] for k in ("h2", "F4", "F7b")}
        if "F7a" in ref:
            diffs["F7a"] = minev["F7a"] - ref["F7a"]
        res[name] = {"c7": ref, "m5": minev, "diff": diffs}
        print(name)
        for k in ("h2", "F4", "F7a", "F7b"):
            if k in ref:
                print(f"  {k:4s} c7={ref[k]:.4f} m5={minev[k]:.4f} diff={diffs[k]:+.4f}")
    with open(os.path.join(DATA, "reference.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
