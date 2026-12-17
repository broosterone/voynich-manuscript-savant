"""F1: line-end register effect (B6 replication) on ZL, IT, GC + permutations.

Statistic: Cramer V and NMI of suffix class x position (first, second,
middle, penultimate, last) on prose lines with >= 5 clean tokens.
Permutations: 1,000 global token shuffles (control), 5 line-order shuffles
(robustness, must be invariant), 100 within-line word shuffles (destructive).
"""
import json, os, sys, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import c6lib as L

RNG = np.random.default_rng(20261216)
CLASSES = L.SUFFIX_CLASSES + ['other']
CIDX = {c: i for i, c in enumerate(CLASSES)}

def pos_index(n):
    idx = [0, 1] + [2] * (n - 4) + [3, 4]
    assert len(idx) == n
    return idx

def build(corpus, meta):
    rows = []
    for locus, toks in corpus.items():
        if locus not in meta or not L.is_prose(meta[locus]): continue
        if len(toks) < 5: continue
        rows.append(toks)
    return rows

def table_of(rows):
    t = np.zeros((len(CLASSES), 5))
    for toks in rows:
        for p, tok in zip(pos_index(len(toks)), toks):
            t[CIDX[L.suffix_class(tok)], p] += 1
    return t

def stats(t):
    v, chi2 = L.cramers_v(t)
    nmi, mi, h = L.nmi_suffix_position(t)
    return {'V': round(v, 6), 'chi2': round(chi2, 1), 'N': int(t.sum()),
            'NMI': round(nmi, 6), 'MI_bits': round(mi, 6), 'H_suffix': round(h, 6)}

def shuffles(rows, n_perm, mode):
    lengths = [len(r) for r in rows]
    flat = [tok for r in rows for tok in r]
    suffix = np.array([CIDX[L.suffix_class(t)] for t in flat])
    pos = np.concatenate([pos_index(n) for n in lengths])
    vs = []
    for _ in range(n_perm):
        if mode == 'global':
            s = RNG.permutation(suffix)
            p = pos
        elif mode == 'within-line':
            s = suffix.copy()
            start = 0
            for n in lengths:
                s[start:start+n] = RNG.permutation(s[start:start+n])
                start += n
            p = pos
        t = np.zeros((len(CLASSES), 5))
        np.add.at(t, (s, p), 1)
        vs.append(L.cramers_v(t)[0])
    return np.array(vs)

def run(name, corpus, meta):
    rows = build(corpus, meta)
    t = table_of(rows)
    res = stats(t)
    res['name'] = name
    res['lines'] = len(rows)
    gl = shuffles(rows, 1000, 'global')
    res['shuffle_global'] = {'max': round(float(gl.max()), 6), 'p99': round(float(np.percentile(gl, 99)), 6), 'mean': round(float(gl.mean()), 6)}
    # line-order permutation: 5 reps, must be invariant
    order_v = []
    for _ in range(5):
        perm = [rows[i] for i in RNG.permutation(len(rows))]
        order_v.append(L.cramers_v(table_of(perm))[0])
    res['line_order'] = {'max_abs_diff': round(float(max(abs(v - res['V']) for v in order_v)), 12)}
    wl = shuffles(rows, 100, 'within-line')
    res['within_line_shuffle'] = {'max': round(float(wl.max()), 6), 'mean': round(float(wl.mean()), 6)}
    res['replicates'] = bool(res['V'] >= 0.10 and res['V'] > res['shuffle_global']['max'])
    # per-class line-final odds ratios (last vs middle)
    last, mid = t[:, 4], t[:, 2]
    n_last, n_mid = last.sum(), mid.sum()
    ors = {}
    for i, c in enumerate(CLASSES):
        ors[c] = round(float(((last[i] + .5) / (n_last - last[i] + .5)) / ((mid[i] + .5) / (n_mid - mid[i] + .5))), 4)
    res['line_final_odds_ratios'] = ors
    res['table'] = {c: {p: int(t[i, j]) for j, p in enumerate(['first', 'second', 'middle', 'penult', 'last'])} for i, c in enumerate(CLASSES)}
    return res

def main():
    corpora, meta, lines = L.get_corpora()
    out = {}
    for name in ('ZL', 'IT', 'GCnative', 'GCmapped'):
        out[name] = run(name, corpora[name], meta)
        print(name, json.dumps({k: out[name][k] for k in ('V', 'chi2', 'N', 'NMI', 'replicates', 'shuffle_global', 'within_line_shuffle', 'line_order')}))
    json.dump(out, open(os.path.join(L.DATA, 'f1_line_end.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
