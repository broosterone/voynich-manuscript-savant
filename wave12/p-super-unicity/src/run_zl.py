#!/usr/bin/env python3
"""E3: super-unicity applied to ZL.

E3a  inventory feasibility of disjoint homophonic models over the ZL EVA
     letter inventory (pre-registered predictions).
E3b  ZL word types decoded under the Naibbe character-level family
     (pre-registered meaningfulness gate and predictions).
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from super_unicity import decodings, homophonic_model, min_witness_length, naibbe_model

ZL = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt"
NAIBBE_DATA = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave1/c1-naibbe/data"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "zl.json")

LATIN23 = "abcdefghilmnopqrstuvxyz"   # Naibbe normalisation: no j,k,w


def zl_words(limit=None):
    words = []
    with open(ZL, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#"):
                continue
            if line.startswith("<f"):
                line = line.split(">", 1)[-1]
            line = re.sub(r"<!.*?>", "", line)
            line = re.sub(r"<[^>]*>", " ", line)
            for tok in re.findall(r"[a-z]+", line):
                words.append(tok)
                if limit and len(words) >= limit:
                    return words
    return words


def inventory(words):
    c = Counter(ch for w in words for ch in w)
    return sorted(c)


def main():
    words = zl_words()
    inv = inventory(words)
    G = len(inv)
    results = {"inventory_size": G, "inventory": inv, "n_word_tokens": len(words)}

    # ---- E3a: inventory feasibility ----
    def disjoint_model(letters, H):
        # round-robin over the inventory: disjoint iff len(letters)*H <= G
        mapping = {L: [inv[(i * H + h) % G] for h in range(H)] for i, L in enumerate(letters)}
        return homophonic_model(mapping)

    cases = {}
    for name, letters, H, predicted_feasible in (
        ("P23_H1", LATIN23, 1, True),
        ("P23_H2", LATIN23, 2, False),
        ("P26_H1", "abcdefghijklmnopqrstuvwxyz", 1, False),
    ):
        need = len(letters) * H
        feasible = need <= G
        m = disjoint_model(letters, H)
        r = min_witness_length(m, 6)
        Ls = r["L_star"] if r and not r.get("capped") else None
        cases[name] = {
            "letters": len(letters), "homophones": H, "glyphs_needed": need,
            "inventory": G, "disjoint_feasible": feasible,
            "predicted_feasible": predicted_feasible,
            "prediction_match": feasible == predicted_feasible,
            "witness_L_star": Ls,
            "expected_L_star": None if feasible else 1,
            "outcome_match": (Ls is None) if feasible else (Ls == 1),
        }
    results["E3a_inventory"] = cases

    # ---- E3b: ZL word types under the Naibbe family ----
    rows = [(r["code"], r["glyphs"]) for r in csv.DictReader(open(os.path.join(NAIBBE_DATA, "naibbe_tables.csv"), encoding="utf-8-sig"))]
    T = naibbe_model(rows)
    seen = set()
    types = []
    for w in words:
        if w not in seen and len(w) <= 8:
            seen.add(w)
            types.append(w)
        if len(types) >= 200:
            break
    per = []
    for w in types:
        dec, trunc = decodings(T, tuple(w), L_max=len(w), cap=50, node_cap=500000)
        per.append({"word": w, "n": len(dec), "truncated": trunc,
                    "examples": dec[:3]})
    n = len(per)
    seg = [x for x in per if x["n"] >= 1]
    coverage = len(seg) / n
    counts = sorted(x["n"] for x in seg)
    results["E3b_naibbe_zl"] = {
        "types_checked": n,
        "coverage_fraction": coverage,
        "meaningful_gate": 0.5,
        "meaningful": coverage >= 0.5,
        "ambiguous_fraction_among_segmentable": (sum(1 for x in seg if x["n"] >= 2) / len(seg)) if seg else None,
        "median_decodings": counts[len(counts) // 2] if counts else None,
        "max_decodings": max(counts) if counts else None,
        "truncated_fraction": sum(1 for x in per if x["truncated"]) / n,
        "examples": per[:15],
    }
    with open(OUT, "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2)[:5000])


if __name__ == "__main__":
    main()
