#!/usr/bin/env python3
"""M2 template grammar: generate, measure, report.

Generators: UNI (control), TPL-MARG, TPL-COND, TPL-POS, TPL-CHAIN (ceiling),
COPY (positive control). Metrics: S_dep, position NMI, h2, hapax, V.
"""
from __future__ import annotations
import json, sys, time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tpllib
import vstats

N = 38718
SEED = 20261216
N_REP = 20
N_PERM_GEN = 99
N_PERM_ZL = 999


def position_nmi(lines):
    """B6/G3-style NMI between B6 suffix class and first/middle/last position."""
    lines = [ln for ln in lines if len(ln) >= 2]
    words = [w for ln in lines for w in ln]
    pos = []
    for ln in lines:
        n = len(ln)
        pos.extend(0 if i == 0 else (2 if i == n - 1 else 1) for i in range(n))
    sc = {}
    suffixes = np.array([sc.setdefault(tpllib.b6_suffix_class(w), len(sc)) for w in words], np.int64)
    pos = np.array(pos, np.int64)
    return vstats.nmi_from_codes(suffixes, pos)


def summarize(lines):
    words = [w for ln in lines for w in ln]
    c = Counter(words)
    V = len(c)
    hap = sum(1 for v in c.values() if v == 1) / V
    _, h2 = vstats.char_entropies([vstats.split_glyphs(w) for w in words])
    return {'tokens': len(words), 'V': V, 'hapax_share': hap, 'h2': h2,
            'pos_nmi': position_nmi(lines)}


def main():
    t0 = time.time()
    zl = tpllib.load_zl()
    model = tpllib.TplModel(zl)
    cal = json.load(open(HERE.parent / 'data' / 'calibration.json'))
    out = {'reference': {}, 'generators': {}}

    ref = summarize(zl)
    ref['s_dep'] = vstats.s_dep(zl, n_perm=N_PERM_ZL, seed=SEED)
    out['reference'] = ref
    print('ZL reference:', json.dumps({k: (round(v,4) if isinstance(v,float) else v) for k,v in ref.items() if k!='s_dep'}), 'S_dep', round(ref['s_dep']['delta'],4), flush=True)

    specs = {
        'UNI': ('uni', {}),
        'TPL-MARG': ('marg', dict(stem_a=cal['marg']['a'], stem_k=cal['marg']['k'], stem_eps=cal['marg']['eps'])),
        'TPL-COND': ('cond', dict(stem_a=cal['cond']['a'], stem_k=cal['cond']['k'], stem_eps=cal['cond']['eps'])),
        'TPL-POS': ('pos', dict(stem_a=cal['cond']['a'], stem_k=cal['cond']['k'], stem_eps=cal['cond']['eps'])),
        'TPL-CHAIN': ('chain', dict(stem_a=cal['cond']['a'], stem_k=cal['cond']['k'], stem_eps=cal['cond']['eps'])),
        'COPY': ('copy', {}),
    }
    for name, (kind, kw) in specs.items():
        reps = []
        for r in range(N_REP):
            rng = np.random.default_rng(SEED + 1 + r)
            if kind == 'uni':
                gen = tpllib.generate_unigram(zl, rng, n_tokens=N)
            elif kind == 'copy':
                gen = tpllib.generate_copy(zl, rng, p_copy=0.1, n_tokens=N)
            else:
                gen = model.generate(kind, rng, n_tokens=N, **kw)
            s = summarize(gen)
            s['s_dep'] = vstats.s_dep(gen, n_perm=N_PERM_GEN, seed=SEED + 100 + r)['delta']
            reps.append(s)
        agg = {}
        for key in ('s_dep', 'pos_nmi', 'h2', 'hapax_share', 'V'):
            vals = np.array([x[key] for x in reps], float)
            agg[key] = {'mean': float(vals.mean()), 'sd': float(vals.std(ddof=1)),
                        'min': float(vals.min()), 'max': float(vals.max())}
        out['generators'][name] = agg
        print(name, 'S_dep %.4f +/- %.4f  posNMI %.4f  h2 %.3f  hapax %.3f  V %.0f' % (
            agg['s_dep']['mean'], agg['s_dep']['sd'], agg['pos_nmi']['mean'],
            agg['h2']['mean'], agg['hapax_share']['mean'], agg['V']['mean']), flush=True)

    with open(HERE.parent / 'data' / 'results.json', 'w') as fh:
        json.dump(out, fh, indent=1)
    print('done in %.1fs' % (time.time() - t0), flush=True)

if __name__ == '__main__':
    main()
