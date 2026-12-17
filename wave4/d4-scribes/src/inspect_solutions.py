import json, sys
import numpy as np
sys.path.insert(0,'src')
from cluster import match_accuracy, nmi
prim = json.load(open('data/primary_FS2_ZL.json'))
cur = np.array(prim['currier'])
for k in ('2','5','6'):
    lab = np.array(prim['gmm'][k]['labels'])
    print('=== GMM k=%s  ARI=%.3f NMI=%.3f acc=%.3f ===' % (k, prim['gmm'][k]['ari_currier'], prim['gmm'][k]['nmi_currier'], match_accuracy(lab, cur)))
    for c in sorted(set(lab)):
        m = lab == c
        a = (cur[m] == 'A').sum(); b = (cur[m] == 'B').sum()
        print('  cluster %d: n=%3d  A=%3d B=%3d' % (c, m.sum(), a, b))
# how many pages change Currier majority across k=6 clusters
lab6 = np.array(prim['gmm']['6']['labels'])
print('\nk=6 cluster sizes', np.bincount(lab6))
lab2 = np.array(prim['gmm']['2']['labels'])
print('k=2 cluster sizes', np.bincount(lab2))
# ARI between k=2 and k=6 solutions
from cluster import ari
print('ARI(k2,k6)=', ari(lab2, lab6))
