"""Bootstrap CIs (over paragraphs) for the main effect sizes. Exploratory addendum."""
import json
import collections
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / 'data'
SEED = 20261216
B = 500


def tvd(ca, cb):
    na, nb = sum(ca.values()), sum(cb.values())
    return 0.5 * sum(abs(ca.get(k, 0) / na - cb.get(k, 0) / nb) for k in set(ca) | set(cb))


def per_paragraph(p):
    init = collections.Counter([p['words'][0]]) if p['words'] else collections.Counter()
    fin = collections.Counter([p['words'][-1]]) if p['words'] else collections.Counter()
    cont = collections.Counter(ln[0] for ln in p['lines'][1:] if ln)
    nonfin = collections.Counter(ln[-1] for ln in p['lines'][:-1] if ln)
    return init, cont, fin, nonfin


def jaccard_top(ca, cb, k=10):
    ta = {w for w, _ in sorted(ca.items(), key=lambda kv: (-kv[1], kv[0]))[:k]}
    tb = {w for w, _ in sorted(cb.items(), key=lambda kv: (-kv[1], kv[0]))[:k]}
    return len(ta & tb) / len(ta | tb) if ta | tb else float('nan')


if __name__ == '__main__':
    out = {}
    for tp in ['ZL', 'IT']:
        paras = [json.loads(l) for l in open(DATA / f'paragraphs_{tp.lower()}.jsonl')]
        parts = [per_paragraph(p) for p in paras]
        rng = np.random.default_rng(SEED)
        vals = collections.defaultdict(list)
        for _ in range(B):
            idx = rng.integers(0, len(paras), len(paras))
            init, cont, fin, nonfin = (collections.Counter() for _ in range(4))
            for i in idx:
                a, b, c, d = parts[i]
                init.update(a); cont.update(b); fin.update(c); nonfin.update(d)
            gi = sum(1 for w in init.elements() if w[0] in 'ptkf')
            ni = sum(init.values()) - gi
            gc = sum(1 for w in cont.elements() if w[0] in 'ptkf')
            nc = sum(cont.values()) - gc
            vals['S1'].append(tvd(init, cont))
            vals['S3'].append(tvd(fin, nonfin))
            vals['OR'].append((gi * nc) / (ni * gc) if ni and gc else float('nan'))
            vals['jaccard'].append(jaccard_top(init, fin))
        out[tp] = {k: {'median': float(np.nanmedian(v)),
                       'q025': float(np.nanquantile(v, .025)),
                       'q975': float(np.nanquantile(v, .975))} for k, v in vals.items()}
    print(json.dumps(out, indent=1))
    with open(DATA / 'bootstrap_ci.json', 'w') as fh:
        json.dump(out, fh, indent=1)
