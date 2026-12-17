#!/usr/bin/env python3
"""Log2 of the number of distinct arrangements that keep every word boundary
glyph, every word length and every line membership (the D5 equivalence class).

For each line and each group of non-boundary positions sharing
(length, first glyph, last glyph), the tokens can be permuted freely:
k! / prod_t(m_t!) distinct arrangements.
"""
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decoy_battery import load_lines, DATA  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main():
    out = {}
    for name in ("ZL", "IT"):
        lines = load_lines(DATA / f"{'ZL3b' if name == 'ZL' else 'IT2a'}-n.txt")
        log2_total = 0.0
        groups = 0
        for line in lines:
            by = defaultdict(Counter)
            for w in line[1:-1]:
                by[(len(w), w[0], w[-1])][w] += 1
            for key, ctr in by.items():
                k = sum(ctr.values())
                if k < 2:
                    continue
                ways = math.factorial(k)
                for m in ctr.values():
                    ways //= math.factorial(m)
                if ways > 1:
                    log2_total += math.log2(ways)
                    groups += 1
        out[name] = {"log2_arrangements": log2_total,
                     "arrangements_lower_bound": f"2^{log2_total:.1f}",
                     "groups": groups}
    (ROOT / "data" / "tie_counts.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
