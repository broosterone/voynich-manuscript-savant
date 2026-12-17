#!/usr/bin/env python3
"""Assemble the statistic x corpus table from data/results_*.json."""
from __future__ import annotations

import glob
import json
import os
import sys

ORDER = ["ZL", "IT", "NAIBBE", "TIMM", "LATIN"]


def load(pattern):
    out = {}
    for path in glob.glob(pattern):
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
        out[rec["name"]] = rec
    return out


def row(name, scope, rec):
    r = rec[scope]
    e = r["stats"]["edge"]
    d = r["stats"]["dep"]
    def fmt(s):
        b = s["bootstrap"]
        return (f"{s['delta']:.4f} | {s['p']:.3f} | {s['normalised']:.3f} | "
                f"[{b['ci99_lo']:.4f}, {b['ci99_hi']:.4f}]")
    return (f"| {name} | {r['n_words']} | {e['n']} | {fmt(e)} | {d['n']} | {fmt(d)} |")


def main():
    data = load(os.path.join(os.path.dirname(__file__), "..", "data", "results_*.json"))
    for scope in ("full", "truncated"):
        print(f"\n### {scope}\n")
        print("| corpus | words | edge n | edge delta | p | norm | CI99 | dep n | dep delta | p | norm | CI99 |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for name in ORDER:
            if name in data and scope in data[name]:
                print(row(name, scope, data[name]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
