"""B9 power check: copy mechanism on the ZL CHAIN pairs.

With probability q the successor copies the predecessor, otherwise it is drawn
from the observed successor marginal. 100 replicates, B = 100 exchange
permutations inside pages, detection = p <= 0.05 for M_letter.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
B7 = Path('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave4/b7-paragraphs/data')

Q = [0.05, 0.1, 0.2]
REPS = 100
B = 100


def main():
    pages = C.load_voynich_pages(B7 / 'paragraphs_zl.jsonl')
    vocab = C.Vocab()
    for paras in pages.values():
        for p in paras:
            for w in p['words']:
                vocab(w)
    lut = C.LetterLUT({v: k for k, v in vocab.code.items()})
    blocks = []
    for paras in pages.values():
        if len(paras) >= 2:
            blocks.append((np.array([vocab(p['words'][-1]) for p in paras]),
                           np.array([vocab(p['words'][0]) for p in paras])))
    u = np.concatenate([b[0][:-1] for b in blocks])
    v = np.concatenate([b[1][1:] for b in blocks])
    b_id = np.concatenate([np.full(len(b[0]) - 1, i) for i, b in enumerate(blocks)])
    ul = lut.last[u]
    rng = np.random.Generator(np.random.PCG64(C.SEED + 999))
    out = {}
    for q in Q:
        det = 0
        for _ in range(REPS):
            mask = rng.random(len(u)) < q
            vv = np.where(mask, u, rng.choice(v, size=len(v), replace=True))
            vvf = lut.first[vv]
            obs = C.mi(ul, vvf)
            null = []
            for _ in range(B):
                vp = vvf.copy()
                for bi in np.unique(b_id):
                    m = np.flatnonzero(b_id == bi)
                    vp[m] = vvf[m][rng.permutation(len(m))]
                null.append(C.mi(ul, vp))
            p = (1 + int(np.sum(np.array(null) >= obs))) / (1 + B)
            det += p <= 0.05
        out[str(q)] = det / REPS
        print('q', q, 'power', out[str(q)], flush=True)
    with open(DATA / 'power_check.json', 'w') as f:
        json.dump({'q': Q, 'reps': REPS, 'B': B, 'detection_rate_p05': out}, f, indent=1)


if __name__ == '__main__':
    main()
