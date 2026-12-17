"""T2 runner: reserved-element family on ZL, IT and a planted Latin control."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus
import t2

ROOT = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
DATA = os.path.join(HERE, "..", "data")
SEED = 20261216


def rows_of(segs):
    """Rows as lists of glyph lists (None -> [])."""
    rows = []
    for s in segs:
        for a, b in s["rows"]:
            row = []
            for tok in s["tokens"][a:b]:
                row.append(corpus.glyphs(tok) if tok is not None else [])
            rows.append(row)
    return rows


def analyse(rows, label, top_marks=14):
    initial, pairs, total_signs, n_tok, n_int = t2.tally(rows)
    I0 = t2.admissible(initial)
    out = {"label": label, "tokens": n_tok, "interior_words": n_int,
           "interior_signs": total_signs, "I0": I0, "n_I0": len(I0)}
    if I0:
        best, sets = t2.best_family(pairs, I0, top_marks=top_marks)
        fam = t2.summarize_family(sets)
        fam["share"] = best / total_signs if total_signs else 0.0
        fam["explained"] = best
        out["family"] = fam
    else:
        out["family"] = None
    return out, rows, pairs, total_signs


def bootstrap_share(rows, I0, total_signs, nrep=200, top_marks=14):
    rng = np.random.default_rng(SEED)
    shares = []
    for r in range(nrep):
        idx = rng.integers(0, len(rows), len(rows))
        sub = [rows[i] for i in idx]
        _, pairs, ts, _, _ = t2.tally(sub)
        if not I0:
            shares.append(0.0)
            continue
        best, _ = t2.best_family(pairs, I0, top_marks=top_marks)
        shares.append(best / ts if ts else 0.0)
    return [float(np.percentile(shares, 2.5)), float(np.percentile(shares, 97.5))]


def main():
    res = {}
    zl = corpus.load_zl(ROOT)
    it = corpus.load_it(ROOT)
    for segs, label in ((zl, "ZL"), (it, "IT")):
        rows = rows_of(segs)
        out, rows, pairs, ts = analyse(rows, label)
        if out["I0"]:
            out["family"]["share_ci95"] = bootstrap_share(rows, out["I0"], ts)
        # sensitivity: I0 restricted to interior-word initials (S122's scope)
        initial_int = {}
        for row in rows:
            for w in row[1:-1]:
                if w:
                    initial_int[w[0]] = initial_int.get(w[0], 0) + 1
        all_signs = set(g for row in rows for w in row for g in w)
        out["I0_interior_only"] = sorted(
            g for g in all_signs if initial_int.get(g, 0) == 0)
        if out["I0_interior_only"]:
            best, sets = t2.best_family(pairs, out["I0_interior_only"],
                                       top_marks=14)
            fam = t2.summarize_family(sets)
            fam["share"] = best / ts if ts else 0.0
            out["family_interior_only"] = fam
        res[label] = out
        print(label, json.dumps({k: v for k, v in out.items()
                                 if k not in ("I0", "I0_interior_only")}),
              "I0=", out["I0"][:12], "I0_int=", out["I0_interior_only"][:12])

    # --- positive control: plant 4 marks on 9 bases in Latin ---------------
    lat = corpus.load_latin(os.path.join(DATA, "latin_pg218.txt"))
    lrows = [[list(w) for w in s["tokens"]] for s in lat]
    from collections import Counter
    cnt = Counter(g for row in lrows for w in row for g in w)
    bases = [g for g, _ in cnt.most_common(9)]
    marks = ["\u00a7", "\u00b6", "\u2020", "\u2021"]
    assign = {b: marks[i % 4] for i, b in enumerate(bases)}
    ok = 0
    ties = 0
    shares = []
    for r in range(50):
        rng = np.random.default_rng(SEED + 9000 + r)
        prows = []
        for row in lrows:
            prow = []
            for w in row:
                nw = []
                for g in w:
                    nw.append(g)
                    if g in assign and rng.random() < 0.5:
                        nw.append(assign[g])
                prow.append(nw)
            prows.append(prow)
        initial, pairs, ts, _, _ = t2.tally(prows)
        I0 = t2.admissible(initial)
        best, sets = t2.best_family(pairs, I0)
        fam = t2.summarize_family(sets)
        shares.append(best / ts)
        if set(fam["marks"]) == set(marks) and set(fam["bases"]) == set(bases):
            if fam["n_mark_sets_tied"] == 1:
                ok += 1
            else:
                ties += 1
    res["positive_latin"] = {"success_exact_unique": ok / 50,
                             "tied": ties / 50,
                             "mean_share": float(np.mean(shares)),
                             "planted_marks": marks, "planted_bases": bases}
    print("positive:", res["positive_latin"])
    with open(os.path.join(DATA, "t2_results.json"), "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
