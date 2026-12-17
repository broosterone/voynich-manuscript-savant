#!/usr/bin/env python3
"""Post-hoc approximation: random-partition null coverage (lower bound by sampling
5000 random disjoint 2+2 class lists) as a function of K. Shows at which granularity
S129's threshold 48 could possibly discriminate. Writes data/q34_Kcurve.json."""
import json, os, random
import q34_analysis as Q

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SRC, '..', 'data')
faces_by_src = Q.load_faces()
faces = [dict(item=it, **faces_by_src['IT-strict'][it]) for it in sorted(faces_by_src['IT-strict'])]
words = sorted({w for f in faces for w in f['words']})
tokens = [w for f in faces for w in f['words']]
freq = {w: tokens.count(w) for w in words}
rng = random.Random(Q.SEED)
res = {}
for K in [50, 100, 200, 400]:
    vals = []
    for d in range(20):
        # random partition with roughly Zipf-like sizes: assign words by shuffling
        pool = words[:]
        rng.shuffle(pool)
        # equal-size blocks for simplicity (approx null)
        blocks = [pool[i::K] for i in range(K)]
        cmap = {}
        for bi, b in enumerate(blocks):
            for w in b:
                cmap[w] = bi
        masks, R1, R2, UNIV = Q.face_masks(faces, cmap, K)
        best = 0
        for _ in range(5000):
            c = rng.sample(range(K), 4)
            A = masks[c[0]] | masks[c[1]]
            B = masks[c[2]] | masks[c[3]]
            v = Q.covered(A, B, R1, R2, UNIV, 1)
            if v > best:
                best = v
        vals.append(best)
    res[K] = dict(sampled_null_mean=round(sum(vals) / len(vals), 1), sampled_null_max=max(vals), draws=20, samples=5000)
    print(K, res[K], flush=True)
json.dump(res, open(os.path.join(OUT, 'q34_Kcurve.json'), 'w'), indent=1)
print('saved')
