#!/usr/bin/env python3
"""Calibrate stem-inventory parameters (alpha, k) to the ZL token/type economy."""
from __future__ import annotations
import json, sys
from collections import Counter
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tpllib

TARGET_V, TARGET_HAPAX, N = 7022, 0.68, 38718

def economy(lines):
    c = Counter(w for ln in lines for w in ln)
    V = len(c)
    hap = sum(1 for v in c.values() if v == 1) / V
    return V, hap

def score(V, hap):
    return abs(V - TARGET_V) / TARGET_V + abs(hap - TARGET_HAPAX)

zl = tpllib.load_zl()
model = tpllib.TplModel(zl)
print('ZL economy:', economy(zl), flush=True)
print('onsets', len(model.onsets), 'suffixes', len(model.suffixes), 'templates', len(model.templates), 'stems', len(model.stems), flush=True)

results = {}
for variant in ('marg', 'cond'):
    best = None
    for alpha in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0):
        for k in (50, 100, 200, 400, 800, 1200, 1600, 2101):
            rng = np.random.default_rng(20261216)
            gen = model.generate(variant, rng, stem_alpha=alpha, stem_k=k, n_tokens=N)
            V, hap = economy(gen)
            sc = score(V, hap)
            print(f'{variant} alpha={alpha} k={k}: V={V} hap={hap:.3f} score={sc:.3f}', flush=True)
            if best is None or sc < best['score']:
                best = dict(alpha=alpha, k=k, V=V, hap=hap, score=sc)
    results[variant] = best
    print('BEST', variant, best, flush=True)
with open(HERE.parent / 'data' / 'calibration.json', 'w') as fh:
    json.dump(results, fh, indent=1)
