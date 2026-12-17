#!/usr/bin/env python3
"""Extract the 20-line decoded sample and the atom->letter mapping table."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
d = ROOT / "results" / "manuscript"
lines = [l for l in (d / "decoded.txt").read_text().splitlines() if l]
n = len(lines)
idx = [round(i * (n - 1) / 19) for i in range(20)]
sample = [{"line": i + 1, "decoded": lines[i]} for i in idx]
(ROOT / "results" / "decoded_sample.json").write_text(json.dumps(sample, indent=1))

restarts = json.loads((d / "restarts.json").read_text())
metrics = json.loads((d / "metrics.json").read_text())
best = metrics["restart"]
top = restarts[best]["top_letter"]
rows = ["atom\tletter\tprob\t" + "\t".join(f"r{r}" for r in range(len(restarts)))]
for a in sorted(top, key=lambda x: (-restarts[best]["top_prob"][x], x)):
    rows.append("\t".join([a, top[a], f"{restarts[best]['top_prob'][a]:.3f}"] +
                          [restarts[r]["top_letter"][a] for r in range(len(restarts))]))
(ROOT / "results" / "mapping.tsv").write_text("\n".join(rows) + "\n")
print("\n".join(f"{s['line']:5d}  {s['decoded']}" for s in sample))
