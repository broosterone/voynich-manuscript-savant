#!/usr/bin/env python3
"""Summarize the Q06 decoy battery.

For each corpus, statistic and decoy level: mean and SD over the 20 replicates,
the difference to the REAL value, and a verdict.
  B (blind)      |mean - real| <= max(3 SD, 1e-9); for F4 also 3 MC standard errors
  S (sensitive)  otherwise
Writes data/summary.json and prints markdown tables.
"""
import json
from pathlib import Path

import numpy as np

STATS = ["S_dep", "F4", "F7b", "h2", "MIw", "LFP", "TTR"]
LEVELS = ["D0_UNI", "D1_LINE", "D2_WBIG", "D3_GRELAB", "D4_GBIG", "D5_XCHG"]
ROOT = Path(__file__).resolve().parent.parent


def main():
    recs = json.load(open(ROOT / "data" / "decoy_results.json", encoding="utf-8"))
    out = {}
    for corpus in sorted({r["corpus"] for r in recs}):
        rs = [r for r in recs if r["corpus"] == corpus]
        real = next(r for r in rs if r["level"] == "REAL")
        tab = {}
        for st in STATS:
            tol = max(1e-9, 3 * real.get("F4_mc_se", 0.0)) if st == "F4" else 1e-9
            row = {"real": real[st], "tol": tol, "levels": {}}
            for lv in LEVELS:
                vals = np.array([r[st] for r in rs if r["level"] == lv])
                mean, sd = float(vals.mean()), float(vals.std(ddof=1))
                diff = mean - real[st]
                blind = abs(diff) <= max(3 * sd, tol)
                row["levels"][lv] = {"mean": mean, "sd": sd, "diff": diff,
                                    "verdict": "B" if blind else "S"}
            row["blind_levels"] = [lv for lv in LEVELS if row["levels"][lv]["verdict"] == "B"]
            tab[st] = row
        out[corpus] = tab
    (ROOT / "data" / "summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

    for corpus, tab in out.items():
        print(f"\n## {corpus}\n")
        print("| stat | real | " + " | ".join(LEVELS) + " | blind to |")
        print("|---|---|" + "---|" * len(LEVELS) + "---|")
        for st in STATS:
            row = tab[st]
            cells = []
            for lv in LEVELS:
                c = row["levels"][lv]
                cells.append(f"{c['mean']:.4f} ({c['verdict']})")
            print(f"| {st} | {row['real']:.4f} | " + " | ".join(cells)
                  + f" | {len(row['blind_levels'])}/6 |")


if __name__ == "__main__":
    main()
