"""Q56 exploratory follow-ups (not part of the pre-registered decision).

1. Voynich-based synthetic interleave: write the ZL pages row-major into the page
   slots, so the true path is the interleave, and run the same I-pair estimator.
   This checks whether the estimator has power on Voynich-like text at all.
2. Post-hoc inflation (sub-question D): mean best-of-23 order gain per line on ZL
   and on Timm, i.e. how much apparent gain a per-line rule choice can manufacture.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gridlib as G
import part_b as B

DATA = HERE.parent / "data"


def voynich_interleave_check():
    pages = B.load_pages("ZL")
    interl = B.interleave_blocks(pages, 4)
    model = G.Markov([r["units"] for pg in interl for r in pg], 1)
    pool = B.start_pool(interl)
    W, I = B.collect_pairs(interl)
    # local pools: starts from the same next page
    Iloc = []
    for a, b in zip(interl, interl[1:]):
        bmap = {r["line"]: r for r in b}
        local = [rb["units"][0] for rb in b if rb["marker"] == "+" and rb["units"]]
        if not local:
            continue
        for r in a:
            rb = bmap.get(r["line"])
            if rb is not None and rb["marker"] == "+" and r["marker"] != "=" and r["units"] and rb["units"]:
                Iloc.append((r["units"][-1], rb["units"][0], local))
    out = {"W": B.pair_stats(W, model, pool), "I": B.pair_stats(I, model, pool),
           "I_local_null": B.pair_stats(Iloc, model, pool)}
    print("Voynich synthetic interleave K4:", out)
    return out


def inflation():
    lines = G.load_lines()
    out = {}
    zl = lines["ZL"]
    units = [G.group_units(r["units"], "U1") for r in zl]
    keep = [(r, u) for r, u in zip(zl, units) if len(u) >= 16]
    qo = []
    for r, _ in keep:
        if r["quire"] not in qo:
            qo.append(r["quire"])
    qa = {q: i % 2 == 0 for i, q in enumerate(qo)}
    test = [u for r, u in keep if not qa[r["quire"]]]
    train = [u for r, u in keep if qa[r["quire"]]]
    timm = G.group_units("".join(G.latin_units(DATA / "timm_selfcitation.txt", "U1")), "U1")
    zl_lengths = [len(u) for u in units]
    tw = G.wrap_to_lengths(timm, zl_lengths)
    tw = [u for u in tw if len(u) >= 16]
    half = len(tw) // 2
    for name, tr, te in (("ZL", train, test), ("TIMM", tw[:half], tw[half:])):
        model = G.Markov(tr, 1)
        best, means = [], []
        for u in te:
            d, ntr = G.line_deltas(u, model)
            if not d:
                continue
            b = max(d.values())
            best.append(max(0.0, b))
            means.append(np.mean(list(d.values())))
        out[name] = {"n_lines": len(best), "mean_best_gain": float(np.mean(best)),
                     "q90_best_gain": float(np.percentile(best, 90)),
                     "mean_grid_gain": float(np.mean(means))}
        print(name, out[name])
    return out


if __name__ == "__main__":
    res = {"voynich_synthetic_interleave": voynich_interleave_check(),
           "inflation": inflation()}
    json.dump(res, open(DATA / "exploratory.json", "w", encoding="utf-8"), indent=1)
    print("done")
