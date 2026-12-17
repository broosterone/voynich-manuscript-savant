import sys, json, time
import numpy as np
sys.path.insert(0, 'src')
from ivtff import parse, page_tokens, clean_text
from features import build, suffix_vocab, page_features
from cluster import kmeans, silhouette, calinski_harabasz, gmm_diag, gmm_full, ari, nmi, match_accuracy

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
IT = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt'
out = {}
pagesZ, names, X, metaZ, toks = build(ZL, 50, True, 'FS2')
currier = np.array([metaZ[p]['L'] for p in pagesZ])

def sweep(X, ks=range(2, 11), gks=range(1, 11)):
    km = {k: None for k in ks}
    for k in ks:
        lab, C, inertia = kmeans(X, k, n_restarts=200, seed=0)
        km[k] = {'sil': silhouette(X, lab), 'ch': calinski_harabasz(X, lab), 'labels': lab.tolist()}
    gm = {}
    for k in gks:
        g = gmm_diag(X, k, n_restarts=20, seed=0)
        gm[k] = {'bic': g['bic'], 'll': g['ll'], 'labels': g['labels'].tolist()}
    return km, gm

# ---- 1. permutation null for ARI (from primary) ----
prim = json.load(open('data/primary_FS2_ZL.json'))
currier = np.array(prim['currier'])
rng = np.random.default_rng(7)
perm = {}
for k in ('2', '5', '6'):
    lab = np.array(prim['gmm'][k]['labels'])
    obs = ari(lab, currier)
    null = np.array([ari(lab, rng.permutation(currier)) for _ in range(1000)])
    perm[k] = {'observed': obs, 'mean': float(null.mean()), 'p95': float(np.percentile(null, 95)),
               'p': float((1 + (null >= obs).sum()) / 1001)}
print('permutation', perm)
out['permutation'] = perm

# ---- 2. FS1 suffix-only ----
pages, names1, X1, meta1, _ = build(ZL, 50, True, 'FS1')
c1 = np.array([meta1[p]['L'] for p in pages])
km1, gm1 = sweep(X1)
b1s = max(km1, key=lambda k: km1[k]['sil']); b1g = min(gm1, key=lambda k: gm1[k]['bic'])
out['FS1'] = {'dims': X1.shape[1], 'best_sil_k': int(b1s), 'best_bic_k': int(b1g),
             'ari_k2_gmm': ari(gm1[2]['labels'], c1), 'ari_k5_gmm': ari(gm1[5]['labels'], c1),
             'ari_best_gmm': ari(gm1[b1g]['labels'], c1), 'sil': {str(k): km1[k]['sil'] for k in km1},
             'bic': {str(k): gm1[k]['bic'] for k in gm1}}
print('FS1', out['FS1'])

# ---- 3. all pages (no L requirement), evaluate on A/B subset ----
pagesA, namesA, XA, metaA, _ = build(ZL, 50, False, 'FS2')
labA_cur = np.array([metaA[p].get('L') for p in pagesA])
sub = np.array([i for i, l in enumerate(labA_cur) if l in ('A', 'B')])
cs = labA_cur[sub]
gmA_all = {}
for k in (2, 5, 6):
    gm = gmm_diag(XA, k, n_restarts=20, seed=0)
    gmA_all[k] = {'bic': gm['bic'], 'ari_currier_subset': ari(np.array(gm['labels'])[sub], cs)}
lab2A, _, _ = kmeans(XA, 2, n_restarts=200, seed=0)
gmA_all['kmeans2'] = {'sil': silhouette(XA, lab2A), 'ari_currier_subset': ari(lab2A[sub], cs)}
out['all_pages'] = {'n': len(pagesA), 'n_AB': len(sub), 'results': gmA_all}
print('all pages', gmA_all)

# ---- 4. IT replication ----
pagesI, namesI, XI, metaI, toksI = build(IT, 50, True, 'FS2')
cI = np.array([metaI[p]['L'] for p in pagesI])
common = sorted(set(pagesI) & set(pages))
idxI = [pagesI.index(p) for p in common]; idxZ = [pagesZ.index(p) for p in common]
print('IT pages', len(pagesI), 'common with ZL', len(common))
gmI2 = gmm_diag(XI, 2, n_restarts=20, seed=0)
gmZ2 = gmm_diag(X[:, :], 2, n_restarts=20, seed=0)
# best k on IT
bicsI = {k: gmm_diag(XI, k, n_restarts=20, seed=0)['bic'] for k in range(1, 11)}
bI = min(bicsI, key=bicsI.get)
gmIb = gmm_diag(XI, bI, n_restarts=20, seed=0)
gmZb = gmm_diag(X, bI, n_restarts=20, seed=0)
out['IT'] = {'n': len(pagesI), 'best_bic_k': int(bI),
            'ari_currier_k2': ari(gmI2['labels'], cI),
            'ari_currier_best': ari(gmIb['labels'], cI),
            'cross_zl_it_k2': ari(np.array(gmZ2['labels'])[idxZ], np.array(gmI2['labels'])[idxI]),
            'cross_zl_it_best': ari(np.array(gmZb['labels'])[idxZ], np.array(gmIb['labels'])[idxI]),
            'currier_agreement_common': ari(np.array(prim['currier'])[idxZ], cI[idxI]),
            'bic': {str(k): bicsI[k] for k in bicsI}}
print('IT', out['IT'])

# ---- 5. split-half ----
metaP, pagesP = parse(ZL)
full_toks = page_tokens(pagesP, 'P')
# reconstruct per-line tokens in order
line_toks = {p: [] for p in pagesZ}
for p in pagesZ:
    for locus, code, body in pagesP.get(p, []):
        kind = code[1] if len(code) > 1 and code[0] in '@+=*&~' else code[:1]
        if kind == 'P':
            line_toks[p].append(clean_text(body))
half1, half2 = {}, {}
for p in pagesZ:
    ls = line_toks[p]
    half1[p] = [t for i, l in enumerate(ls) if i % 2 == 0 for t in l]
    half2[p] = [t for i, l in enumerate(ls) if i % 2 == 1 for t in l]
suf2, suf3 = suffix_vocab([toks[p] for p in pagesZ])
def mat(td):
    rows = [page_features(td[p], suf2, suf3) for p in pagesZ]
    Z = np.array([[r[n] for n in names] for r in rows], dtype=float)
    return (Z - Z.mean(0)) / np.where(Z.std(0) > 0, Z.std(0), 1.0)
Z1, Z2 = mat(half1), mat(half2)
sh = {}
for k in (2, int(max(gm, key=lambda k: -gm[k]['bic'])) if False else 6):
    g1 = gmm_diag(Z1, k, n_restarts=20, seed=0)
    g2 = gmm_diag(Z2, k, n_restarts=20, seed=0)
    sh[k] = ari(g1['labels'], g2['labels'])
out['split_half'] = {'ari': {str(k): v for k, v in sh.items()}, 'min_tokens_half': min(min(len(half1[p]), len(half2[p])) for p in pagesZ)}
print('split half', out['split_half'])

# ---- 6. PCA-10 full-cov GMM ----
Xc = X - X.mean(0)
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
P = Xc @ Vt[:10].T
bicsP = {}
for k in range(1, 11):
    g = gmm_full(P, k, n_restarts=10, seed=0)
    bicsP[k] = {'bic': g['bic'], 'ari_currier': ari(g['labels'], currier)}
bP = min(bicsP, key=lambda k: bicsP[k]['bic'])
out['PCA10_fullGMM'] = {'best_bic_k': int(bP), 'results': {str(k): bicsP[k] for k in bicsP},
                        'explained_var': float((S[:10] ** 2).sum() / (S ** 2).sum())}
print('PCA10', out['PCA10_fullGMM'])

json.dump(out, open('data/secondary.json', 'w'), indent=1)
print('saved data/secondary.json')
