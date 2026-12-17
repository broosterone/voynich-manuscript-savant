import json, sys
import numpy as np
sys.path.insert(0,'src')
from ivtff import parse, page_tokens, clean_text
from features import build, suffix_vocab, page_features
from cluster import gmm_diag, ari, nmi
ZL='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
IT='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt'
out={}
pages, names, X, meta, toks = build(ZL, 50, True, 'FS2')
cur = np.array([meta[p]['L'] for p in pages])
prim = json.load(open('data/primary_FS2_ZL.json'))
# NMI clusters vs Currier and vs section
sect = np.array([meta[p].get('I','?') for p in pages])
for k in ('2','5','6'):
    lab = np.array(prim['gmm'][k]['labels'])
    out['nmi_k%s' % k] = {'currier': nmi(lab, cur), 'section': nmi(lab, sect)}
print('NMI', out)
# split-half at k=5 (post hoc) - reuse construction
metaP, pagesP = parse(ZL)
line_toks={p:[] for p in pages}
for p in pages:
    for locus, code, body in pagesP.get(p, []):
        kind = code[1] if len(code)>1 and code[0] in '@+=*&~' else code[:1]
        if kind=='P': line_toks[p].append(clean_text(body))
h1={p:[t for i,l in enumerate(line_toks[p]) if i%2==0 for t in l] for p in pages}
h2={p:[t for i,l in enumerate(line_toks[p]) if i%2==1 for t in l] for p in pages}
suf2,suf3=suffix_vocab([toks[p] for p in pages])
def mat(td):
    rows=[page_features(td[p],suf2,suf3) for p in pages]
    Z=np.array([[r[n] for n in names] for r in rows],float)
    return (Z-Z.mean(0))/np.where(Z.std(0)>0,Z.std(0),1)
Z1,Z2=mat(h1),mat(h2)
for k in (5,):
    out['split_half_k%d' % k] = ari(gmm_diag(Z1,k,20,0)['labels'], gmm_diag(Z2,k,20,0)['labels'])
    print('split half k=%d ARI=%.3f' % (k, out['split_half_k%d' % k]))
# cross-transcription at k=6
pagesI, namesI, XI, metaI, toksI = build(IT, 50, True, 'FS2')
common=sorted(set(pagesI)&set(pages))
iI=[pagesI.index(p) for p in common]; iZ=[pages.index(p) for p in common]
for k in (2,5,6):
    z=gmm_diag(X,k,20,0)['labels']; it=gmm_diag(XI,k,20,0)['labels']
    out['cross_k%d' % k] = ari(np.array(z)[iZ], np.array(it)[iI])
    print('cross ZL-IT k=%d ARI=%.3f' % (k, out['cross_k%d' % k]))
json.dump(out, open('data/posthoc.json','w'), indent=1)
