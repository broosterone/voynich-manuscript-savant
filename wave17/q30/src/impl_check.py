#!/usr/bin/env python3
"""Implementation check: reversing line order must flip the sign of Z."""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import q30lib as Q  # noqa: E402

ROOT = HERE.parent
PROJ = ROOT.parents[1]
base = Q.load_lines(PROJ / "wave5/c7-ciphers/data/corpora/NAIBBE.txt")[:1189]
inj = Q.inject(base, random.Random(20261217), rate=0.10)
z1 = Q.directed_score(inj)["z"]
z2 = Q.directed_score(inj[::-1])["z"]
out = {"z_forward": z1, "z_reversed": z2, "abs_sum": abs(z1 + z2),
       "passes": abs(z1 + z2) < 1e-9}
with open(ROOT / "data/impl_check.json", "w") as f:
    json.dump(out, f, indent=1)
print(out)
