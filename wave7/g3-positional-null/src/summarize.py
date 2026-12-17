#!/usr/bin/env python3
"""G3: apply the pre-registered decision rules to data/results_*.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
MARGIN = 0.01


def verdict(pos, obs, margin=MARGIN):
    if abs(pos - obs) <= margin:
        return "EXPLAINED"
    return "UNDER-EXPLAINED" if pos < obs else "OVERSHOOT"


def main():
    for tag in sys.argv[1:] or ["main"]:
        path = DATA / f"results_{tag}.json"
        if not path.exists():
            print(f"missing {path}")
            continue
        res = json.load(open(path, encoding="utf-8"))
        print(f"===== {tag} =====")
        print(f"{'corpus':6} {'stat':10} {'observed':>9} {'POS mean':>9} {'POS 2.5-97.5':>18} {'UNI mean':>9} {'verdict':>16}")
        for cid, r in res.items():
            for stat in ("mi_within", "mi_break"):
                obs = r["observed"][stat]["delta"]
                pos = r["pos"][stat]
                uni = r["uni"][stat]["mean"]
                print(f"{cid:6} {stat:10} {obs:9.4f} {pos['mean']:9.4f} "
                      f"[{pos['q025']:7.4f},{pos['q975']:7.4f}] {uni:9.4f} "
                      f"{verdict(pos['mean'], obs):>16}")
            for stat in ("h2", "H_word", "H_word_mm"):
                obs = r["observed"][stat]
                pos = r["pos"][stat]
                uni = r["uni"][stat]["mean"]
                print(f"{cid:6} {stat:10} {obs:9.4f} {pos['mean']:9.4f} "
                      f"[{pos['q025']:7.4f},{pos['q975']:7.4f}] {uni:9.4f} {'':>16}")
            if "bootstrap_within" in r:
                b = r["bootstrap_within"]
                h = r["halfsampling_within"]
                print(f"       CI boot [{b['ci95'][0]:.4f},{b['ci95'][1]:.4f}] (mean {b['mean']:.4f})"
                      f"  half [{h['ci95'][0]:.4f},{h['ci95'][1]:.4f}] (SE {h['se_full']:.4f})")
                print(f"       residual delta {r['residual_delta']:.4f}  "
                      f"strata delta { {k: round(v['delta'], 4) for k, v in r['strata_delta_observed'].items()} }")
                print(f"       strata pairs { {k: v['n_pairs'] for k, v in r['strata_observed'].items()} }")
            print()


if __name__ == "__main__":
    main()
