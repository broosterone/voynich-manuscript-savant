#!/usr/bin/env python3
"""Exploratory size-matched check: truncate every corpus to NAIBBE's token count.

NAIBBE is the smallest corpus (11,554 clean tokens), so the equal-size sample is
not actually equal. This post-hoc check recomputes all features at 11,554 tokens.
Not part of the pre-registered verdict.
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
sys.path.insert(0, str(HERE))
from features import FEATURES, compute

ORDER = ["ZL", "IT", "NAIBBE", "TIMM", "SHUF_V", "LATIN", "ITALIAN"]


def trunc(lines, target):
    out, n = [], 0
    for ln in lines:
        out.append(ln)
        n += len(ln)
        if n >= target:
            break
    return out


def main():
    with open(DATA / "corpora_sample.json", encoding="utf-8") as fh:
        cs = json.load(fh)
    target = sum(len(ln) for ln in cs["NAIBBE"])
    rows = {}
    for cid in ORDER:
        lines = trunc(cs[cid], target)
        kind = "prose" if cid in ("LATIN", "ITALIAN") else "eva"
        r = compute(lines, kind)
        rows[cid] = {
            "F1_h2": r["h2"], "F2_Hword": r["H_word_mm"], "F3_zipf": r["zipf"],
            "F4_mi_within": r["mi_within"]["Delta"], "F5_mi_break": r["mi_break"]["Delta"],
            "F6_edge": r["edge"]["Delta"], "F7_pos_nmi": r["pos"]["NMI"],
            "F8_hapax": r["hapax_rate"], "F9_h1": r["h1"], "F10_mean_len": r["mean_len"],
        }
    with open(DATA / "features_min.csv", "w", encoding="utf-8") as fh:
        fh.write("corpus," + ",".join(FEATURES) + "\n")
        for c in ORDER:
            fh.write(c + "," + ",".join(f"{rows[c][f]:.6f}" for f in FEATURES) + "\n")
    print((DATA / "features_min.csv").read_text())


if __name__ == "__main__":
    main()
