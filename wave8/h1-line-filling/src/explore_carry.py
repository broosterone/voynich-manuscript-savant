#!/usr/bin/env python3
"""EXPLORATORY (added after the primary results): carry-over packing.

The word that does not fit a line starts the next one, as a scribe would do.
Not part of the pre-registered decision."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import h1lib  # noqa: E402

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
OUT = HERE.parent / "data"
SEED = 20261216
R = 200
NPERM = 99


def main():
    name = "ZL"
    records = h1lib.load_corpus(SHARED / "ZL3b-n.txt", name)
    text = h1lib.Text.observed(records)
    lex = h1lib.Lexicon(text)
    widths = [r["width"] for r in records]
    rng = np.random.default_rng(SEED + 11)
    reg_V, reg_NMI, reg_Vlm, nmi3, sdep, h2, mlens = [], [], [], [], [], [], []
    ors = {s: [] for s in h1lib.SUFFIX_NAMES}
    for _ in range(R):
        lines = h1lib.gen_lines(lex, widths, rng, mode="carry")
        reg = h1lib.register_stats(lines, lex)
        reg_V.append(reg["V"])
        reg_NMI.append(reg["NMI"])
        reg_Vlm.append(reg["V_last_middle"])
        for s in h1lib.SUFFIX_NAMES:
            ors[s].append(reg["OR_last_middle"][s])
        nmi3.append(h1lib.pos_nmi3(lines, lex)["NMI"])
        sdep.append(h1lib.sdep_stats(lines, lex, NPERM, rng)["delta"])
        h2.append(h1lib.h2_stat(lines, lex))
        tot = {p: 0.0 for p in h1lib.POSITIONS}
        cnt = {p: 0 for p in h1lib.POSITIONS}
        for arr in lines:
            n = len(arr)
            for i, t in enumerate(arr):
                p = h1lib.position_class(i, n)
                tot[p] += lex.lengths[t]
                cnt[p] += 1
        mlens.append({p: tot[p] / cnt[p] for p in h1lib.POSITIONS})

    def summ(v):
        a = np.asarray(v)
        return {"mean": float(a.mean()), "p2.5": float(np.percentile(a, 2.5)),
                "p97.5": float(np.percentile(a, 97.5))}

    res = {"note": "EXPLORATORY carry-over variant, added after primary results; ZL only",
           "R": R, "register_V": summ(reg_V), "register_NMI": summ(reg_NMI),
           "register_V_last_middle": summ(reg_Vlm),
           "OR_last_middle": {s: summ(v)["mean"] for s, v in ors.items()},
           "pos_nmi3": summ(nmi3), "sdep_delta": summ(sdep), "h2": summ(h2),
           "mean_len_by_pos": {p: float(np.mean([m[p] for m in mlens])) for p in h1lib.POSITIONS}}
    with open(OUT / "explore_carry.json", "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
