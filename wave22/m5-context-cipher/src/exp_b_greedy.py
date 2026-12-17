#!/usr/bin/env python3
"""Experiment B: greedy minimal-key refinement.

Starts from the context-free codebook and splits the most frequent group by its
most frequent following letter, one glyph per step. S_dep is recorded at every K
(199 permutations on the path; the crossing is re-measured with 999).
Writes ../data/exp_b.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import m5lib  # noqa: E402

LATIN = os.path.join(ROOT, "wave2", "e1-bounds", "data", "latin_pg218.txt")


def main():
    lines = m5lib.load_lines(LATIN)
    words = m5lib.context_words(lines, cross_lines=True)
    recs = m5lib.greedy_refinement(words, steps=40, n_perm=199)
    crossing = next((r for r in recs if r["S_dep"] >= 0.18), None)
    out = {"path": recs, "crossing": crossing}
    if crossing is not None:
        # re-measure the crossing with the full permutation count
        qvals = sorted({q for ln in words for w in ln for _p, q in w if q != m5lib.END}) + [m5lib.END]
        letters = sorted({p for ln in words for w in ln for p, _q in w})
        pq = {}
        for ln in words:
            for w in ln:
                for p, q in w:
                    pq[(p, q)] = pq.get((p, q), 0) + 1
        # rebuild the partition at the crossing step by replaying the splits
        parts = {p: [frozenset(qvals)] for p in letters}
        n_split = sum(1 for r in recs if r["K"] < crossing["K"])
        splits = [r["split"] for r in recs if "split" in r][:n_split]
        for sp in splits:
            p, qstar = sp["p"], sp["q"]
            Q = next(Q for Q in parts[p] if qstar in Q)
            Q2 = frozenset(q for q in Q if q != qstar)
            parts[p] = [x for x in parts[p] if x != Q] + [frozenset([qstar]), Q2]
        book, gid = {}, 0
        for p in letters:
            for Q in parts[p]:
                book[(p, Q)] = [gid]
                gid += 1

        def cell_of(p, q):
            for Q in parts[p]:
                if q in Q:
                    return (p, Q)
            raise KeyError((p, q))

        import numpy as np
        enc = m5lib.encode(words, cell_of, book, np.random.default_rng(m5lib.SEED))
        full = m5lib.s_dep(enc, n_perm=999)
        out["crossing_full"] = {"K": gid, "S_dep": full, "h2": m5lib.h2([w for ln in enc for w in ln])[1],
                               "F7b": m5lib.position_nmi(enc)}
        print("crossing", crossing["K"], "full", round(full["delta"], 4), "p", full["p"])
    with open(os.path.join(DATA, "exp_b.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    for r in recs[:12]:
        print(r["K"], round(r["S_dep"], 4), r.get("split"))


if __name__ == "__main__":
    main()
