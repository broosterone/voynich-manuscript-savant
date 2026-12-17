import sys, time
sys.path.insert(0, 'src')
import numpy as np
from q17lib import *

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
rows = load_rows(f'{DATA}/ZL3b-n.txt', 'ZL')
ds = attach_counts(build_sites(rows))
folds, _ = assign_folds(ds)
T = sum((d['n0']+d['n1']) for d in ds); theta = T/T.sum()
rng = np.random.default_rng(42)

# null calibration
mx = []
t0=time.time()
for r in range(60):
    sim = simulate_counts(ds, theta, odds=1.0, rng=rng)
    res = score_pairs(sim, folds)
    mx.append(max(v['dLL'] for v in res.values()))
mx = np.array(mx)
print('null max dLL: mean %.2f q50 %.2f q90 %.2f q99 %.2f max %.2f  frac>=4.6 %.3f' % (mx.mean(), np.median(mx), np.percentile(mx,90), np.percentile(mx,99), mx.max(), (mx>=4.6).mean()))
print('null time', round(time.time()-t0,1))

for (A,B) in [(2,0),(0,2),(3,1),(1,3),(3,0),(2,1)]:
    ok = wrong = abst = 0
    for r in range(25):
        sim = simulate_counts(ds, theta, odds=9.0, gain=A, lose=B, rng=rng)
        d = decide(score_pairs(sim, folds))
        if d['decision']=='abstain': abst += 1
        elif (d['gainer'],d['loser'])==(A,B): ok += 1
        else: wrong += 1
    print('gain %s lose %s: correct %d wrong %d abstain %d' % (FAMILY[A], FAMILY[B], ok, wrong, abst))
