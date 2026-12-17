"""Exploratory control for D3-G: is the conjoint > facing page-similarity gap
explained by shared Currier language (scribe proxy)? Stratify pairs by whether both
pages carry the same Currier A/B label. Post hoc, no gate."""
import json
import re
import sys

import numpy as np

sys.path.insert(0, 'src')
from tfidf import page_vectors, cosine, BIFOLIA, ZL, SEED


def currier_labels(path):
    labels = {}
    cur = None
    with open(path, encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            line = raw.rstrip('\n')
            m = re.match(r'^<(f[^>\.]+)>', line)
            if m:
                cur = m.group(1)
                continue
            if cur and line.startswith('#'):
                if 'Currier' in line:
                    if 'language A' in line:
                        labels[cur] = 'A'
                    elif 'language B' in line:
                        labels[cur] = 'B'
    return labels


def main():
    vecs = page_vectors(ZL)
    lab = currier_labels(ZL)
    conf, conj, fac = [], [], []
    for p, q in BIFOLIA:
        pr, pv, qr, qv = f'f{p}r', f'f{p}v', f'f{q}r', f'f{q}v'
        for x, y in ((pr, pv), (qr, qv)):
            if x in vecs and y in vecs:
                conf.append((cosine(vecs[x], vecs[y]), lab.get(x) == lab.get(y)))
        if pv in vecs and qr in vecs:
            conj.append((cosine(vecs[pv], vecs[qr]), lab.get(pv) == lab.get(qr)))
    ids = list(vecs)
    for x, y in zip(ids, ids[1:]):
        if re.fullmatch(r'f\d+v', x) and re.fullmatch(r'f\d+r', y):
            fac.append((cosine(vecs[x], vecs[y]), lab.get(x) == lab.get(y)))

    out = {}
    for same in (True, False):
        cj = [c for c, s in conj if s == same]
        fc = [c for c, s in fac if s == same]
        out['same_currier' if same else 'diff_currier'] = {
            'n_conjoint': len(cj), 'n_facing': len(fc),
            'mean_conjoint': float(np.mean(cj)) if cj else None,
            'mean_facing': float(np.mean(fc)) if fc else None,
            'diff': float(np.mean(cj) - np.mean(fc)) if cj and fc else None}
    cj_same = np.array([c for c, s in conj if s])
    fc_same = np.array([c for c, s in fac if s])
    pool = np.concatenate([cj_same, fc_same])
    rng = np.random.default_rng(SEED)
    obs = cj_same.mean() - fc_same.mean()
    cnt = 0
    for _ in range(10000):
        perm = rng.permutation(pool)
        d = perm[:len(cj_same)].mean() - perm[len(cj_same):].mean()
        if abs(d) >= abs(obs):
            cnt += 1
    out['same_currier']['p_two_sided'] = (1 + cnt) / 10001
    print(json.dumps(out, indent=1))
    with open('data/results_tfidf_control.json', 'w') as fh:
        json.dump(out, fh, indent=1)


if __name__ == '__main__':
    main()
