"""Supplement: line-order invariance (exact) and destructive within-line controls.

F1: the suffix x position contingency table must be exactly identical after
    permuting line order (integer check, stronger than the float 1e-12 rule).
F2: Delta after line-order permutation (5 reps) and after within-line word
    shuffling (20 reps, destructive).
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import c6lib as L
import f1_line_end as F1
import f2_dep as F2

RNG = np.random.default_rng(20261217)

def f1_exact(corpora, meta):
    out = {}
    for name in ('ZL', 'IT', 'GCmapped'):
        rows = F1.build(corpora[name], meta)
        base = F1.table_of(rows)
        same = True
        for _ in range(5):
            perm = [rows[i] for i in RNG.permutation(len(rows))]
            same &= bool(np.array_equal(F1.table_of(perm), base))
        out[name] = {'table_identical_after_line_permutation': same}
    return out

def dep_fast(lines, name, b_perm):
    A, B, lid, _ = F2.pair_arrays(lines, name)
    vocab = {g: i for i, g in enumerate(sorted(set(A) | set(B)))}
    a = np.array([vocab[x] for x in A]); b = np.array([vocab[x] for x in B]); V = len(vocab)
    i_obs = F2.mi_idx(a, b, V, V)
    order = np.argsort(lid, kind='stable'); a_s, b_s, lid_s = a[order], b[order], lid[order]
    perms = []
    for k in range(b_perm):
        r = RNG.random(len(b_s))
        idx = np.lexsort((r, lid_s))
        perms.append(F2.mi_idx(a_s, b_s[idx], V, V))
    return i_obs - float(np.mean(perms))

def main():
    corpora, meta, raw = L.get_corpora()
    out = {'f1_exact': f1_exact(corpora, meta), 'f2_line_order': {}, 'f2_within_line_destructive': {}}
    print('F1 exact table invariance:', out['f1_exact'])
    for name in ('ZL', 'IT', 'GCmapped', 'GCnative'):
        lines = [t for t in corpora[name].values() if t]
        obs = dep_fast(lines, name, 99)
        # line-order permutation
        diffs = []
        for _ in range(5):
            perm = [lines[i] for i in RNG.permutation(len(lines))]
            diffs.append(abs(dep_fast(perm, name, 99) - obs))
        # destructive: shuffle words within each line
        dest = []
        for _ in range(20):
            shuf = [list(RNG.permutation(t)) for t in lines]
            dest.append(dep_fast(shuf, name, 99))
        out['f2_line_order'][name] = round(float(max(diffs)), 6)
        out['f2_within_line_destructive'][name] = {'max': round(float(max(dest)), 6), 'mean': round(float(np.mean(dest)), 6)}
        print(name, 'line-order max|dDelta|', out['f2_line_order'][name], 'destructive Delta', out['f2_within_line_destructive'][name])
    json.dump(out, open(os.path.join(L.DATA, 'f1f2_supplement.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
