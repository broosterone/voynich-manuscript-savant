import json, sys, collections
import numpy as np
sys.path.insert(0,'src')
from features import build
from cluster import gmm_diag, ari
ZL='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
pages, names, X, meta, toks = build(ZL, 50, True, 'FS2')
prim = json.load(open('data/primary_FS2_ZL.json'))
lab6 = np.array(prim['gmm']['6']['labels'])
lab5 = np.array(prim['gmm']['5']['labels'])
I = [meta[p].get('I','?') for p in pages]
print('section (I) counts:', collections.Counter(I))
for k, lab in (('5', lab5), ('6', lab6)):
    print('=== k=%s ===' % k)
    for c in sorted(set(lab)):
        m = lab == c
        print(' cluster', c, 'n=%d' % m.sum(), dict(collections.Counter(np.array(I)[m])))
# post hoc split-half at k=5 and cross-transcription at k=6 would need rerun; skip here
