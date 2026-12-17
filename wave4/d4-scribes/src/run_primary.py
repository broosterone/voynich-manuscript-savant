import sys, json, time
import numpy as np
sys.path.insert(0, 'src')
from features import build
from cluster import kmeans, silhouette, calinski_harabasz, gmm_diag, ari, nmi, match_accuracy

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
t0 = time.time()
pages, names, X, meta, toks = build(ZL, min_tokens=50, require_L=True, feature_set='FS2')
currier = np.array([meta[p]['L'] for p in pages])
print('n pages', len(pages), 'dims', X.shape[1], 'A/B', (currier == 'A').sum(), (currier == 'B').sum())

# k-means sweep
km = {}
for k in range(2, 11):
    lab, C, inertia = kmeans(X, k, n_restarts=200, seed=0)
    km[k] = {'sil': silhouette(X, lab), 'ch': calinski_harabasz(X, lab),
             'inertia': inertia, 'labels': lab.tolist(),
             'ari_currier': ari(lab, currier), 'nmi_currier': nmi(lab, currier)}
    print('kmeans k=%2d sil=%.3f CH=%.1f ARI=%.3f' % (k, km[k]['sil'], km[k]['ch'], km[k]['ari_currier']))

# GMM sweep
gm = {}
for k in range(1, 11):
    g = gmm_diag(X, k, n_restarts=20, seed=0)
    gm[k] = {'bic': g['bic'], 'll': g['ll'], 'labels': g['labels'].tolist(),
             'ari_currier': ari(g['labels'], currier), 'nmi_currier': nmi(g['labels'], currier)}
    print('gmm k=%2d BIC=%.1f LL=%.1f ARI=%.3f' % (k, g['bic'], g['ll'], gm[k]['ari_currier']))

best_km = max(km, key=lambda k: km[k]['sil'])
best_gm = min(gm, key=lambda k: gm[k]['bic'])
print('best kmeans by silhouette:', best_km)
print('best GMM by BIC:', best_gm)

out = {'n_pages': len(pages), 'dims': X.shape[1], 'pages': pages,
       'currier': currier.tolist(), 'feature_names': names,
       'kmeans': {str(k): v for k, v in km.items()},
       'gmm': {str(k): v for k, v in gm.items()},
       'best_kmeans_sil': int(best_km), 'best_gmm_bic': int(best_gm),
       'runtime_s': time.time() - t0}
json.dump(out, open('data/primary_FS2_ZL.json', 'w'), indent=1)
print('saved data/primary_FS2_ZL.json  runtime %.1fs' % (time.time() - t0))
