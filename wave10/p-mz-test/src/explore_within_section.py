#!/usr/bin/env python3
"""EXPLORATORY (not pre-registered): within-section I_MZ for the Voynich.

Question: is the high Voynich I_MZ in the primary analysis merely section
heterogeneity (different vocabulary per section)? We recompute I_MZ inside a
single section (herbal, recipes), first 10,000 tokens, 200-token segments,
min_freq=10, and compare with the Latin/Italian values at the same settings.
Writes data/explore_within_section.json only.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import imz
from run_experiments import PROJ, DATA, load_jsonl, SEED, N_TOKENS, SEG

sec = {}
with open(PROJ / "wave3/b5-sections/data/section_map.csv") as f:
    for row in csv.DictReader(f):
        sec[row["page"]] = row["S1"]

out = {}
for name, path in (("ZL", "wave1/b1-corpus/data/tokens_zl.jsonl"),
                   ("IT", "wave1/b1-corpus/data/tokens_it.jsonl")):
    toks, pages = load_jsonl(PROJ / path, 10**9)
    for section in ("herbal", "recipes"):
        keep = [t for t, p in zip(toks, pages) if sec.get(p) == section][:N_TOKENS]
        if len(keep) < N_TOKENS:
            out[f"{name}_{section}"] = {"error": f"only {len(keep)} tokens"}
            continue
        lengths = [SEG] * (N_TOKENS // SEG)
        r = imz.analyze(keep, lengths, 10)
        null = imz.permutation_null(keep, lengths, 10, 200, np.random.default_rng(SEED))
        obs = r["summary"]["weighted_mean"]
        out[f"{name}_{section}"] = {
            "n_tokens": N_TOKENS, "section": section,
            "weighted_mean": obs, "mean": r["summary"]["mean"],
            "n_types": r["summary"]["n_types"],
            "null_mean": float(null.mean()), "null_sd": float(null.std()),
            "p_value": (1.0 + float(np.sum(null >= obs))) / (len(null) + 1.0),
        }
        print(f"{name} {section:10s} I_w={obs:+.4f} null={null.mean():+.4f}+-{null.std():.4f} p={out[f'{name}_{section}']['p_value']:.3f}")

with open(DATA / "explore_within_section.json", "w") as f:
    json.dump(out, f, indent=1)
print("wrote", DATA / "explore_within_section.json")
