#!/usr/bin/env python3
"""Post-hoc (not pre-registered) coarseness sweep: M22 of a grouping rule as a function of K,
with a matched random-partition null. Writes data/q34_sweep.json."""
import json, os
import q34_analysis as Q

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SRC, '..', 'data')
faces_by_src = Q.load_faces()
res = {}
draws = 20
for src in ['IT-strict', 'ZL-strict']:
    faces = [dict(item=it, **faces_by_src[src][it]) for it in sorted(faces_by_src[src])]
    res[src] = {}
    for rule in ['suf2', 'stem2', 'edit1']:
        res[src][rule] = []
        for K in [6, 8, 10, 13, 16, 20, 25, 30]:
            tokens = [w for f in faces for w in f['words']]
            cmap0, _ = Q.build_class_map(tokens, rule, K=K)
            cmap, cnt, order = Q.reindex_with_other(cmap0)
            K2 = len(order)
            masks, R1, R2, UNIV = Q.face_masks(faces, cmap, K2)
            sizes = [len({w for w, c in cmap.items() if c == k}) for k in range(K2)]
            v, wit, _ = Q.max_coverage(masks, R1, R2, UNIV, 2, 1)
            vals = Q.null_max(sizes, faces, 2, 1, draws, Q.SEED + K)
            res[src][rule].append(dict(K=K2, M22=v, null_mean=round(sum(vals) / len(vals), 2),
                                      null_max=max(vals), p=(1 + sum(x >= v for x in vals)) / (draws + 1)))
            print(src, rule, K2, v, res[src][rule][-1], flush=True)
json.dump(res, open(os.path.join(OUT, 'q34_sweep.json'), 'w'), indent=1)
print('saved')
