import sys, json, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, 'src')
from features import build, suffix_vocab, page_features
from cluster import kmeans, silhouette, gmm_diag, ari

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
_pages, _names, _X, _meta, _toks = build(ZL, 50, True, 'FS2')
_currier = np.array([_meta[p]['L'] for p in _pages])
_sizes = [len(_toks[p]) for p in _pages]
_pool = [t for p in _pages for t in _toks[p]]

def one(rep):
    rng = np.random.default_rng(1000 + rep)
    synth = [list(rng.choice(_pool, size=s, replace=True)) for s in _sizes]
    suf2, suf3 = suffix_vocab(synth)
    rows = [page_features(t, suf2, suf3) for t in synth]
    nm = list(rows[0].keys())
    Z = np.array([[r[n] for n in nm] for r in rows], dtype=float)
    Z = (Z - Z.mean(0)) / np.where(Z.std(0) > 0, Z.std(0), 1.0)
    bics = {k: gmm_diag(Z, k, n_restarts=20, seed=0)['bic'] for k in range(1, 11)}
    best_bic = min(bics, key=bics.get)
    sils = {}
    lab2 = None
    for k in range(2, 11):
        lab, C, _ = kmeans(Z, k, n_restarts=200, seed=0)
        sils[k] = silhouette(Z, lab)
        if k == 2:
            lab2 = lab
    best_sil = max(sils, key=sils.get)
    g = gmm_diag(Z, best_bic, n_restarts=20, seed=0)
    return {'rep': rep, 'best_bic_k': int(best_bic), 'bic_gain': float(bics[1] - bics[best_bic]),
            'best_sil_k': int(best_sil), 'max_sil': float(sils[best_sil]),
            'ari_k2_currier': float(ari(lab2, _currier)),
            'ari_bestgmm_currier': float(ari(g['labels'], _currier))}

if __name__ == '__main__':
    t0 = time.time()
    with Pool(8) as pool:
        res = pool.map(one, range(100))
    json.dump(res, open('data/null_resampling.json', 'w'), indent=1)
    print('DONE %.0fs' % (time.time() - t0))
