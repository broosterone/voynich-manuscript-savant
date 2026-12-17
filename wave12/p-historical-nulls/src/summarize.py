#!/usr/bin/env python3
"""Percentile placement of the Voynich in the historical null distribution."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
RES = PROJ / "results"

STATS = [
    ("h2", lambda r: r["h2"]),
    ("H_word_mm", lambda r: r["H_word_mm"]),
    ("mi_within_Delta", lambda r: r["mi_within"]["Delta"]),
    ("edge_Delta", lambda r: r["edge"]["Delta"]),
    ("hapax_rate", lambda r: r["hapax_rate"]),
    ("pos_bigram_NMI", lambda r: r["pos_bigram"]["NMI"]),
    ("pos_eva_NMI", lambda r: r["pos_eva"]["NMI"]),
]
# primary six (pos_eva_NMI is a secondary variant)
PRIMARY = {s for s, _ in STATS} - {"pos_eva_NMI"}


def rank(v, vals):
    n = len(vals)
    lo = sum(1 for x in vals if x < v)
    eq = sum(1 for x in vals if x == v)
    r = (lo + 0.5 * eq) / n
    if v < min(vals):
        label = "outside"
    elif v > max(vals):
        label = "outside"
    elif r <= 2 / n or r >= 1 - 2 / n:
        label = "tail"
    else:
        label = "inside"
    return {"rank": r, "percentile": 100 * r, "two_sided_tail_pct": 100 * min(r, 1 - r),
            "label": label, "n": n, "min": min(vals), "max": max(vals),
            "median": sorted(vals)[n // 2] if n % 2 else 0.5 * (sorted(vals)[n // 2 - 1] + sorted(vals)[n // 2])}


def main():
    data = json.loads((RES / "metrics.json").read_text(encoding="utf-8"))
    hist = data["historical"]
    zam = data["voynich"]["ZL"]
    out = {"voynich": {}, "voynich_source_lines": {}, "by_language": {},
           "historical_values": {}, "historical_values_source_lines": {}}
    for name, fn in STATS:
        v = fn(zam)
        vals = [fn(d["primary_rewrap"]) for d in hist.values()]
        out["voynich"][name] = {"value": v, **rank(v, vals), "primary": name in PRIMARY}
        out["historical_values"][name] = {cid: fn(d["primary_rewrap"]) for cid, d in hist.items()}
        vals_s = [fn(d["source_lines"]) for d in hist.values()]
        out["voynich_source_lines"][name] = {"value": v, **rank(v, vals_s)}
        out["historical_values_source_lines"][name] = {cid: fn(d["source_lines"]) for cid, d in hist.items()}
        for lang in ("Latin", "Italian", "German", "Czech"):
            lv = [fn(d["primary_rewrap"]) for d in hist.values() if d["info"]["language"] == lang]
            if len(lv) >= 2:
                out["by_language"].setdefault(name, {})[lang] = rank(v, lv)
    (RES / "percentiles.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{'statistic':16s} {'voy':>9s} {'pct':>6s} {'tail%':>6s} label    min      median   max")
    for name, _ in STATS:
        r = out["voynich"][name]
        print(f"{name:16s} {r['value']:9.4f} {r['percentile']:6.1f} {r['two_sided_tail_pct']:6.1f} "
              f"{r['label']:8s} {r['min']:.4f} {r['median']:.4f} {r['max']:.4f}")
    print()
    for name, _ in STATS:
        if name in out["by_language"]:
            row = out["by_language"][name]
            print(name, {k: f"{v['percentile']:.0f}%" for k, v in row.items()})


if __name__ == "__main__":
    main()
