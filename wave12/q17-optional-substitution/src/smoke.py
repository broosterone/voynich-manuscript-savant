import sys, time
sys.path.insert(0, 'src')
import numpy as np
from q17lib import *

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
rows = load_rows(f'{DATA}/ZL3b-n.txt', 'ZL')
sites = build_sites(rows)
print('sites', len(sites))
print('pages', len({s["page"] for s in sites}))
print('hand dist', {h: sum(1 for s in sites if s['hand']==h) for h in sorted({s['hand'] for s in sites})})
ds = attach_counts(sites)
print('with family', len(ds))
T = sum((d['n0']+d['n1']) for d in ds)
print('family totals', T.astype(int), 'shares', (T/T.sum()).round(3))
print('bucket totals', int(sum(d['N0'] for d in ds)), int(sum(d['N1'] for d in ds)))
folds, fold_of = assign_folds(ds)
t0=time.time()
res = score_pairs(ds, folds)
print('score time', round(time.time()-t0,3))
for p in sorted(res, key=lambda p:-res[p]['dLL']):
    print(FAMILY[p[0]], FAMILY[p[1]], round(res[p]['dLL'],3), round(res[p]['beta'],2))
print(decide(res))

t0=time.time()
rng = np.random.default_rng(1)
sim = simulate_counts(ds, T/T.sum(), odds=9.0, gain=2, lose=0, rng=rng)
res2 = score_pairs(sim, folds)
print('sim time', round(time.time()-t0,3))
print(decide(res2))
