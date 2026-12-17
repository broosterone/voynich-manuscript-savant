"""D3-G: TF-IDF cosine page similarity for confoliate, conjoint and facing pairs.
Descriptive check of the paper's claim: in the Voynich, conjoint ~ confoliate > facing.
ZL is primary (pre-registered); IT is an exploratory replication (no gate)."""
import json
import re
import sys

import numpy as np

sys.path.insert(0, 'src')
from ivtff import parse_pages

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
IT = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt'
SEED = 20261216

# Table 5 of Layfield & Davis 2026, extant bifolia only (p < q)
BIFOLIA = [(1, 8), (2, 7), (3, 6), (4, 5), (9, 16), (10, 15), (11, 14),
           (17, 24), (18, 23), (19, 22), (20, 21), (25, 32), (26, 31), (27, 30), (28, 29),
           (33, 40), (34, 39), (35, 38), (36, 37), (41, 48), (42, 47), (43, 46), (44, 45),
           (49, 56), (50, 55), (51, 54), (52, 53), (57, 66), (58, 65),
           (67, 68), (69, 70), (71, 72),
           (75, 84), (76, 83), (77, 82), (78, 81), (79, 80), (85, 86),
           (87, 90), (88, 89), (93, 96), (94, 95), (99, 102), (100, 101),
           (103, 116), (104, 115), (105, 114), (106, 113), (107, 112), (108, 111)]


def page_vectors(path):
    pages = parse_pages(path)
    docs = {}
    for pid, lines in pages:
        toks = [t for ln in lines for t in ln]
        if toks:
            docs[pid] = toks
    df = {}
    for pid, toks in docs.items():
        for t in set(toks):
            df[t] = df.get(t, 0) + 1
    terms = sorted(t for t, d in df.items() if d >= 2)
    tidx = {t: i for i, t in enumerate(terms)}
    N = len(docs)
    vecs = {}
    for pid, toks in docs.items():
        v = np.zeros(len(terms))
        for t in toks:
            if t in tidx:
                v[tidx[t]] += 1
        v /= max(len(toks), 1)
        for t, i in tidx.items():
            if v[i]:
                v[i] *= np.log(N / df[t])
        n = np.linalg.norm(v)
        if n:
            vecs[pid] = v / n
    return vecs


def cosine(u, v):
    if u is None or v is None:
        return None
    return float(np.dot(u, v))


def pairs_for(vecs):
    conf, conj, fac = [], [], []
    for p, q in BIFOLIA:
        pr, pv, qr, qv = f'f{p}r', f'f{p}v', f'f{q}r', f'f{q}v'
        for x, y in ((pr, pv), (qr, qv)):
            c = cosine(vecs.get(x), vecs.get(y))
            if c is not None:
                conf.append(c)
        c = cosine(vecs.get(pv), vecs.get(qr))
        if c is not None:
            conj.append(c)
    ids = list(vecs)
    for x, y in zip(ids, ids[1:]):
        if re.fullmatch(r'f\d+v', x) and re.fullmatch(r'f\d+r', y):
            c = cosine(vecs[x], vecs[y])
            if c is not None:
                fac.append(c)
    return conf, conj, fac


def perm_test(conj, fac, rng, n=10000):
    obs = np.mean(conj) - np.mean(fac)
    pool = np.array(conj + fac)
    size = len(conj)
    cnt = 0
    for _ in range(n):
        perm = rng.permutation(pool)
        d = perm[:size].mean() - perm[size:].mean()
        if abs(d) >= abs(obs):
            cnt += 1
    return {'diff_conj_minus_facing': float(obs), 'p_two_sided': (1 + cnt) / (n + 1)}


def main():
    out = {}
    for name, path, gated in (('ZL', ZL, True), ('IT', IT, False)):
        vecs = page_vectors(path)
        conf, conj, fac = pairs_for(vecs)
        rng = np.random.default_rng(SEED)
        out[name] = {'gated': gated, 'n_confoliate': len(conf), 'n_conjoint': len(conj),
                     'n_facing': len(fac),
                     'mean_confoliate': float(np.mean(conf)), 'mean_conjoint': float(np.mean(conj)),
                     'mean_facing': float(np.mean(fac)), 'pages': len(vecs)}
        out[name].update(perm_test(conj, fac, rng))
        print(name, out[name])
    with open('data/results_tfidf.json', 'w') as fh:
        json.dump(out, fh, indent=1)


if __name__ == '__main__':
    main()
