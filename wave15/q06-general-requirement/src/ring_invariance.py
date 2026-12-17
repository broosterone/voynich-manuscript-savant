#!/usr/bin/env python3
"""f70v1.12 ring exchange: exact invariance of any weighted distance score.

Reads the repo's own certificate data/codex/proofs.json and checks, with exact
fractions, that the two candidate words have the same multiset of distances to
their four neighbours in every preparation. Then samples weight vectors to show
that the weighted score difference is identically zero.
"""
import json
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def main():
    raw = open(ROOT / "data" / "codex" / "proofs.json", encoding="utf-8").read()
    cert = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])  # strip the fetch wrapper
    out = {}
    for prep, block in cert.items():
        ex = block.get("examples", {}).get("f70v1.12")
        if not ex:
            continue
        dx = [Fraction(s) for s in ex["dx"]]
        dy = [Fraction(s) for s in ex["dy"]]
        rng = np.random.default_rng(20261216)
        W = rng.dirichlet(np.ones(4), size=100000)
        D = np.array([float(a - b) for a, b in zip(dx, dy)])
        diffs = W @ D
        out[prep] = {
            "dx": [str(a) for a in dx],
            "dy": [str(a) for a in dy],
            "multiset_equal": sorted(dx) == sorted(dy),
            "sum_dx": str(sum(dx)),
            "sum_dy": str(sum(dy)),
            "max_abs_weighted_diff": float(np.max(np.abs(diffs))),
            "n_weightings": int(len(W)),
        }
    (ROOT / "data" / "ring_invariance.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
