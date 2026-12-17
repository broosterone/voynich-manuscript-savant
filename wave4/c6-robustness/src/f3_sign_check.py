"""Sign agreement of the top-10 ZL section words in IT and GCmapped (no permutations)."""
import json, os, sys, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import c6lib as L
from f3_sections import section_map, z_scores, SECTIONS, A0

def deltas(corpus, smap):
    pt = collections.defaultdict(list)
    for locus, toks in corpus.items():
        pt[locus.split('.')[0]].extend(toks)
    pages = sorted([p for p in pt if smap.get(p) in SECTIONS], key=lambda p: p)
    vocab = collections.Counter(t for p in pages for t in pt[p])
    V, N = len(vocab), sum(vocab.values())
    words = sorted(w for w, c in vocab.items() if c >= 25)
    widx = {w: i for i, w in enumerate(words)}
    M = np.zeros((len(pages), len(words)))
    for pi, p in enumerate(pages):
        for t in pt[p]:
            if t in widx: M[pi, widx[t]] += 1
    c = M.sum(0); alpha = A0 * (c + 0.5) / (N + 0.5 * V)
    sec = np.array([SECTIONS.index(smap[p]) for p in pages])
    D = np.zeros((6, len(words))); Ys = np.zeros((6, len(words)))
    for s in range(6):
        y = M[sec == s].sum(0); n = y.sum()
        d, z = z_scores(y, c, n, N, alpha)
        D[s] = d; Ys[s] = y
    return words, D, Ys

def main():
    corpora, meta, raw = L.get_corpora()
    smap = section_map()
    wz, Dz, Yz = deltas(corpora['ZL'], smap)
    out = {}
    for name in ('IT', 'GCmapped'):
        wo, Do, Yo = deltas(corpora[name], smap)
        oi = {w: i for i, w in enumerate(wo)}
        res = {}
        for s, sec in enumerate(SECTIONS):
            top = np.argsort(-Dz[s])[:10]
            common = [wz[j] for j in top if wz[j] in oi]
            agree = sum(1 for w in common if np.sign(Dz[s, wz.index(w)]) == np.sign(Do[s, oi[w]]))
            res[sec] = {'top10_tested': len(common), 'same_sign': int(agree)}
        out[name] = res
        print(name, res)
    json.dump(out, open(os.path.join(L.DATA, 'f3_sign_check.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
