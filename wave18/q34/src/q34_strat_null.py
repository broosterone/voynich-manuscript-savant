#!/usr/bin/env python3
"""Post-hoc (not pre-registered) frequency-stratified null.
Block sizes per class are kept, and the token-frequency composition of each block is
kept: words are permuted among blocks only within frequency strata, preserving the
observed block x stratum counts. Writes data/q34_strat_null.json."""
import json, os, random, collections
import q34_analysis as Q

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SRC, '..', 'data')
faces_by_src = Q.load_faces()
res = {}
draws = 200
for src in ['IT-strict', 'ZL-strict']:
    faces = [dict(item=it, **faces_by_src[src][it]) for it in sorted(faces_by_src[src])]
    tokens = [w for f in faces for w in f['words']]
    rng = random.Random(Q.SEED)
    res[src] = {}
    for rule in ['suf2', 'stem2', 'edit1', 'suf3']:
        cmap0, _ = Q.build_class_map(tokens, rule)
        cmap, cnt, order = Q.reindex_with_other(cmap0)
        K = len(order)
        masks, R1, R2, UNIV = Q.face_masks(faces, cmap, K)
        obs, wit, _ = Q.max_coverage(masks, R1, R2, UNIV, 2, 1)
        freq = collections.Counter(tokens)
        words = sorted(cmap)
        fs = sorted(freq[w] for w in words)
        edges = [fs[min(len(fs) - 1, int(q * len(fs) / 10))] for q in range(11)]
        def dec(f):
            for d in range(10):
                if f <= edges[d + 1] or d == 9:
                    return d
            return 9
        strata = collections.defaultdict(list)
        for w in words:
            strata[dec(freq[w])].append(w)
        slots = collections.defaultdict(list)
        for w in words:
            slots[(cmap[w], dec(freq[w]))].append(w)
        vals = []
        for d in range(draws):
            assign = {}
            for s, ws in strata.items():
                want = []
                for b in range(K):
                    want += [b] * len(slots.get((b, s), []))
                pool = ws[:]
                rng.shuffle(pool)
                rng.shuffle(want)
                for w, b in zip(pool, want):
                    assign[w] = b
            masks2, R12, R22, U2 = Q.face_masks(faces, assign, K)
            v, _, _ = Q.max_coverage(masks2, R12, R22, U2, 2, 1)
            vals.append(v)
        res[src][rule] = dict(K=K, M22=obs, null_mean=round(sum(vals) / len(vals), 2),
                              null_max=max(vals), p=(1 + sum(x >= obs for x in vals)) / (draws + 1))
        print(src, rule, res[src][rule], flush=True)
json.dump(res, open(os.path.join(OUT, 'q34_strat_null.json'), 'w'), indent=1)
print('saved')
