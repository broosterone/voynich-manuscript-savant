import sys
sys.path.insert(0, 'src')
import numpy as np
from q17lib import *

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
ds = attach_counts(build_sites(load_rows(f'{DATA}/ZL3b-n.txt', 'ZL')))
folds, _ = assign_folds(ds)
rng = np.random.default_rng(999)

# Aggregate bucket composition is preserved by within-bucket label permutation?
C0 = sum((d['n0'] for d in ds), np.zeros(4)); C1 = sum((d['n1'] for d in ds), np.zeros(4))
print('real aggregate covered', C0.astype(int), 'clear', C1.astype(int))

for rep in range(3):
    perm = []
    for s in ds:
        clear = s['xs'] > s['prev']
        m = s['ms'].copy()
        for mask in (~clear, clear):
            idx = np.where(mask)[0]
            m[idx] = rng.permutation(m[idx])
        n1 = np.bincount(m[clear], minlength=4).astype(float)
        n0 = np.bincount(m[~clear], minlength=4).astype(float)
        perm.append(dict(s, n0=n0, n1=n1, N0=n0.sum(), N1=n1.sum()))
    P0 = sum((d['n0'] for d in perm), np.zeros(4)); P1 = sum((d['n1'] for d in perm), np.zeros(4))
    res = score_pairs(perm, folds)
    best = max(res, key=lambda p: res[p]['dLL'])
    print('rep', rep, 'aggregate covered', P0.astype(int), 'clear', P1.astype(int),
          'max dLL %.2f' % res[best]['dLL'], FAMILY[best[0]], FAMILY[best[1]], 'beta %.2f' % res[best]['beta'])

# Corrected null: permute the clear/covered assignment within each line (keep per-line count).
for rep in range(3):
    perm = []
    for s in ds:
        clear = s['xs'] > s['prev']
        m = s['ms'].copy()
        c = clear.copy(); rng.shuffle(c)
        n1 = np.bincount(m[c], minlength=4).astype(float)
        n0 = np.bincount(m[~c], minlength=4).astype(float)
        perm.append(dict(s, n0=n0, n1=n1, N0=n0.sum(), N1=n1.sum()))
    res = score_pairs(perm, folds)
    best = max(res, key=lambda p: res[p]['dLL'])
    print('corrected-null rep', rep, 'max dLL %.2f' % res[best]['dLL'], FAMILY[best[0]], FAMILY[best[1]])
