#!/usr/bin/env python3
"""Post-hoc (not pre-registered) checks, clearly labelled in REPORT.md:

1. COUPLED positive control: inject an explicit A->B coupling into UNI text
   (with prob lambda set the first glyph of w_{i+1} equal to the last glyph
   of w_i). The S_dep pipeline must detect it.
2. TPL-REP: minimal one-parameter template coupling - with prob q copy the
   previous word's template, else draw from P(template); stem from the
   calibrated conditional stem distribution. Find q* that reaches S_dep 0.18.
"""
from __future__ import annotations
import json, sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tpllib
import vstats

N, SEED, N_REP = 38718, 20261216, 10


def coupled(lines, rng, lam=0.2):
    out = []
    prev = None
    for ln in lines:
        new = []
        for w in ln:
            if prev is not None and rng.random() < lam:
                gl = vstats.split_glyphs(w)
                last = vstats.split_glyphs(prev)[-1]
                w = last + ''.join(gl[1:]) if len(gl) > 1 else last
            new.append(w)
            prev = new[-1]
        out.append(new)
    return out


def tpl_rep(model, rng, q, stem_a, stem_k, stem_eps, n_tokens=N):
    stem_arr, p_stem = model.stem_dist(stem_a, 0.0, stem_k, stem_eps)
    p_tpl = np.array([model.tpl_c[t] for t in model.templates], float); p_tpl /= p_tpl.sum()
    ct = np.cumsum(p_tpl); ct[-1] = 1.0
    cs = np.cumsum(p_stem); cs[-1] = 1.0
    lens = tpllib.line_lengths_to(n_tokens, model.line_lengths)
    words = []
    prev_t = None
    for _ in range(n_tokens):
        if prev_t is not None and rng.random() < q:
            t = prev_t
        else:
            t = int(np.searchsorted(ct, rng.random(), side='right'))
        prev_t = t
        m = stem_arr[int(np.searchsorted(cs, rng.random(), side='right'))]
        words.append(model.templates[t][0] + m + model.templates[t][1])
    out, k = [], 0
    for L in lens:
        out.append(words[k:k+L]); k += L
    return out


def main():
    zl = tpllib.load_zl()
    model = tpllib.TplModel(zl)
    cal = json.load(open(HERE.parent / 'data' / 'calibration.json'))
    out = {}

    # 1. COUPLED positive control
    reps = []
    for r in range(N_REP):
        rng = np.random.default_rng(SEED + 1 + r)
        gen = coupled(tpllib.generate_unigram(zl, rng, n_tokens=N), rng, lam=0.2)
        reps.append(vstats.s_dep(gen, n_perm=99, seed=SEED + 100 + r)['delta'])
    out['COUPLED_lam0.2'] = {'mean': float(np.mean(reps)), 'sd': float(np.std(reps, ddof=1))}
    print('COUPLED', out['COUPLED_lam0.2'], flush=True)

    # 2. TPL-REP q curve
    out['TPL-REP'] = {}
    for q in (0.02, 0.05, 0.1, 0.2, 0.4):
        reps = []
        for r in range(N_REP):
            rng = np.random.default_rng(SEED + 1 + r)
            gen = tpl_rep(model, rng, q, cal['cond']['a'], cal['cond']['k'], cal['cond']['eps'])
            reps.append(vstats.s_dep(gen, n_perm=99, seed=SEED + 100 + r)['delta'])
        out['TPL-REP'][str(q)] = {'mean': float(np.mean(reps)), 'sd': float(np.std(reps, ddof=1))}
        print('TPL-REP q=%s' % q, out['TPL-REP'][str(q)], flush=True)

    with open(HERE.parent / 'data' / 'extra.json', 'w') as fh:
        json.dump(out, fh, indent=1)

if __name__ == '__main__':
    main()
