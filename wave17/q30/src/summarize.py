#!/usr/bin/env python3
"""Collect data/results_*.json into data/summary.csv and data/summary.json."""
import csv
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CONDS = ["NEG", "SPLICE-10", "SPLICE-2", "SPLICE-0.5", "SPLICE-EDIT20",
         "SPLICE-EDIT50", "SPLICE-FARPAIR", "SPLICE-TWOLINE", "WHOLEWORD-10",
         "TIMM", "SCHWARTZ", "LFCUT"]
rows, summary = [], {}
for cond in CONDS:
    recs = json.load(open(DATA / f"results_{cond}.json"))
    arms = {}
    for rec in recs:
        arm = rec.get("arm", "inject")
        arms.setdefault(arm, []).append(rec)
    for arm, rs in arms.items():
        zs = [r["z"] for r in rs]
        det = sum(r["detected"] for r in rs)
        row = {"condition": cond, "arm": arm, "n": len(rs), "detected": det,
               "z_median": round(statistics.median(zs), 3),
               "z_min": round(min(zs), 3), "z_max": round(max(zs), 3)}
        rows.append(row)
        summary[f"{cond}:{arm}"] = row
with open(DATA / "summary.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=["condition", "arm", "n", "detected",
                                       "z_median", "z_min", "z_max"])
    wr.writeheader()
    wr.writerows(rows)
json.dump(summary, open(DATA / "summary.json", "w"), indent=1)
for r in rows:
    print("{condition:<14} {arm:<9} {detected:>2}/{n:<2} median Z {z_median:>6}".format(**r))
