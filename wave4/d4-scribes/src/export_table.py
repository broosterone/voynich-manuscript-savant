import json, sys, csv
import numpy as np
sys.path.insert(0,'src')
from features import build
ZL='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
pages, names, X, meta, toks = build(ZL, 50, True, 'FS2')
prim=json.load(open('data/primary_FS2_ZL.json'))
lab={k:np.array(prim['gmm'][k]['labels']) for k in ('2','5','6')}
km2=np.array(prim['kmeans']['2']['labels'])
with open('data/page_assignments.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['page','currier','section','tokens','gmm_k2','gmm_k5','gmm_k6','kmeans_k2'])
    for i,p in enumerate(pages):
        w.writerow([p, meta[p]['L'], meta[p].get('I',''), len(toks[p]), lab['2'][i], lab['5'][i], lab['6'][i], km2[i]])
print('wrote', len(pages), 'rows')
