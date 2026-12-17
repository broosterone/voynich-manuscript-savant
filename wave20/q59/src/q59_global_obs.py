#!/usr/bin/env python3
'''Observed global-classifier test only (no power simulation), ZL and IT, seed 20261217.'''
import importlib.util, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('q', os.path.join(HERE, 'q59_tests.py'))
q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
rng = np.random.default_rng(q.GRAINE)
res = {}
for tr in ('ZL', 'IT'):
    meta, pages, traits, fol = q.page_set(tr)
    voc = sorted({w for f in fol for w in pages[f]}); ix = {w: i for i, w in enumerate(voc)}
    X = np.zeros((len(fol), len(voc)))
    for i, f in enumerate(fol):
        for w in pages[f]: X[i, ix[w]] = 1
    bif = np.array([meta[f]['Q'] + '-' + meta[f]['B'] for f in fol])
    cahier = np.array([meta[f]['Q'] + '-' + meta[f].get('L', '?') for f in fol])
    strates = dict(cahier_langue=cahier, bifeuillet=bif)
    for trait in q.TRAITS:
        y = q.binaire(traits, fol, trait)
        r = q.tester_gain(X, y, bif, strates, rng); r['pages_avec_trait'] = int(y.sum())
        res['%s|%s' % (tr, trait)] = r
        print(tr, trait, r, flush=True)
    if tr == 'ZL':
        yL = np.array([int(meta[f].get('L') == 'B') for f in fol])
        res['controle_langue_currier'] = q.tester_gain(X, yL, bif, dict(toutes_pages=np.zeros(len(fol))), rng, 500)
        res['controle_langue_currier']['pages_B'] = int(yL.sum())
        print('langue', res['controle_langue_currier'], flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'data', 'q59_global_obs.json'), 'w'), ensure_ascii=False, indent=1)
print('saved', flush=True)