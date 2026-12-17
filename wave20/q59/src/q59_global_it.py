#!/usr/bin/env python3
'''IT-only global-classifier observed test (no power simulation), seed 20261217.'''
import importlib.util, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('q', os.path.join(HERE, 'q59_tests.py'))
q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
rng = np.random.default_rng(q.GRAINE)
tr = 'IT'
meta, pages, traits, fol = q.page_set(tr)
voc = sorted({w for f in fol for w in pages[f]}); ix = {w: i for i, w in enumerate(voc)}
X = np.zeros((len(fol), len(voc)))
for i, f in enumerate(fol):
    for w in pages[f]: X[i, ix[w]] = 1
bif = np.array([meta[f]['Q'] + '-' + meta[f]['B'] for f in fol])
cahier = np.array([meta[f]['Q'] + '-' + meta[f].get('L', '?') for f in fol])
strates = dict(cahier_langue=cahier, bifeuillet=bif)
res = {}
for trait in q.TRAITS:
    y = q.binaire(traits, fol, trait)
    r = q.tester_gain(X, y, bif, strates, rng); r['pages_avec_trait'] = int(y.sum())
    res[trait] = r
    print(trait, r, flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'data', 'q59_global_it.json'), 'w'), ensure_ascii=False, indent=1)
print('saved', flush=True)