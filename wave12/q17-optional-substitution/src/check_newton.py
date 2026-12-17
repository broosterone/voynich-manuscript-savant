import sys
sys.path.insert(0, 'src')
import numpy as np
from scipy.optimize import minimize_scalar
from q17lib import *
from q17lib import _newton_pair, _gain_pair

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
ds = attach_counts(build_sites(load_rows(f'{DATA}/ZL3b-n.txt', 'ZL')))
folds, _ = assign_folds(ds)
T = sum((d['n0']+d['n1']) for d in ds); theta = T/T.sum()

f = 0
tr = [s for s, fo in zip(ds, folds) if fo == f]
theta_tr = sum((s['n0']+s['n1'] for s in tr), np.zeros(4)); theta_tr /= theta_tr.sum()
for (i, j) in [(0,2),(0,3),(2,3)]:
    N = np.array([[s['N0'], s['N1']] for s in tr]).ravel()
    c = np.tile([0.,1.], len(tr))
    M = np.array([[s['n0'], s['n1']] for s in tr])
    nA, nB = M[:,:,i].ravel(), M[:,:,j].ravel()
    b = _newton_pair(N, nA, nB, c, (theta_tr[i], theta_tr[j]))
    def negll(x):
        return -_gain_pair(N, nA, nB, c, (theta_tr[i], theta_tr[j]), float(x))
    r = minimize_scalar(negll, bounds=(-12,12), method='bounded', options={'xatol':1e-10})
    print(FAMILY[i], FAMILY[j], 'newton %.8f  scipy %.8f  dLL %.6f vs %.6f' % (b, r.x, _gain_pair(N,nA,nB,c,(theta_tr[i],theta_tr[j]),b), -r.fun))
