#!/usr/bin/env python3
"""Q30 experiment runner: one pre-registered condition per invocation.

Usage: python3 src/run_experiment.py <condition>
Conditions: NEG SPLICE-10 SPLICE-2 SPLICE-0.5 SPLICE-EDIT20 SPLICE-EDIT50
            SPLICE-FARPAIR SPLICE-TWOLINE WHOLEWORD-10 TIMM SCHWARTZ LFCUT
Writes data/results_<condition>.json (20 replicates, Z and net rate).
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import q30lib as Q  # noqa: E402

ROOT = HERE.parent
PROJ = ROOT.parents[1]
BASE = PROJ / "wave5/c7-ciphers/data/corpora/NAIBBE.txt"
CORPORA = ROOT / "data/corpora"
SEEDS = list(range(20261217, 20261237))
WINDOWS = [(0, 1189), (1189, 2378)]
THRESH = 2.326
NLINES = 1189

INJECT = {
    "NEG": None,
    "SPLICE-10": dict(rate=0.10),
    "SPLICE-2": dict(rate=0.02),
    "SPLICE-0.5": dict(rate=0.005),
    "SPLICE-EDIT20": dict(rate=0.10, edit=0.20),
    "SPLICE-EDIT50": dict(rate=0.10, edit=0.50),
    "SPLICE-FARPAIR": dict(rate=0.10, far_pair=True),
    "SPLICE-TWOLINE": dict(rate=0.10, two_line=True),
    "WHOLEWORD-10": dict(rate=0.10, whole_word=True),
}
GEN = {"TIMM": "timm", "SCHWARTZ": "schwartz", "LFCUT": "lfcut"}


def score(lines):
    s = Q.directed_score(lines)
    return {"z": s["z"], "rate": s["rate"], "n_opp": s["n_opp"],
            "detected": s["z"] >= THRESH}


def main():
    cond = sys.argv[1]
    out = []
    if cond in INJECT:
        base = Q.load_lines(BASE)
        for r, seed in enumerate(SEEDS):
            start, end = WINDOWS[r % 2]
            lines = base[start:end]
            params = INJECT[cond]
            if params:
                lines = Q.inject(lines, random.Random(seed), **params)
            rec = {"rep": r, "seed": seed, "window": [start, end]}
            rec.update(score(lines))
            out.append(rec)
    elif cond in GEN:
        fam = GEN[cond]
        for r, seed in enumerate(SEEDS):
            lines = Q.load_lines(CORPORA / f"{fam}_{seed}.txt", NLINES)
            rec = {"rep": r, "seed": seed, "arm": "as-is"}
            rec.update(score(lines))
            out.append(rec)
            inj = Q.inject(lines, random.Random(seed + 1), rate=0.10)
            rec = {"rep": r, "seed": seed, "arm": "splice-10"}
            rec.update(score(inj))
            out.append(rec)
    else:
        raise SystemExit(f"unknown condition {cond}")
    path = ROOT / "data" / f"results_{cond}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    det = sum(x["detected"] for x in out)
    print(f"{cond}: {det}/{len(out)} detected; Z = " +
          " ".join(f"{x['z']:.2f}" for x in out))


if __name__ == "__main__":
    main()
