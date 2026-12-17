"""B9: matched-N comparison of CHAIN vs within-paragraph dependence (M_letter,
exchange null inside page blocks, N = 533 pairs, 200 subsamples, B = 100)."""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import run_controls as RC

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
B7 = Path('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave4/b7-paragraphs/data')

N_SUB = 533
N_REP = 200
B = 100


def pairs_with_blocks(ps):
    out = []
    for bi, b in enumerate(ps.blocks):
        if ps.kind == 'order':
            u, v = b[ps.ukey][:-1], b[ps.vkey][1:]
        else:
            u, v = b['u'], b['v']
        if len(u):
            out.append((bi, u, v))
    return out


def subsample_excess(ps, lut, rng, n_sub=N_SUB, n_rep=N_REP, B=B):
    blocks = pairs_with_blocks(ps)
    all_u = np.concatenate([u for _, u, _ in blocks])
    all_v = np.concatenate([v for _, _, v in blocks])
    all_b = np.concatenate([np.full(len(v), bi) for bi, (_, _, v) in enumerate(blocks)])
    all_ul = lut.last[all_u]
    all_vf = lut.first[all_v]
    out = []
    n = min(n_sub, len(all_u))
    for _ in range(n_rep):
        sel = rng.choice(len(all_u), size=n, replace=False)
        ul, vf, bsel = all_ul[sel], all_vf[sel], all_b[sel]
        obs = C.mi(ul, vf)
        null = []
        for _ in range(B):
            vp = vf.copy()
            for bi in np.unique(bsel):
                m = np.flatnonzero(bsel == bi)
                vp[m] = vf[m][rng.permutation(len(m))]
            null.append(C.mi(ul, vp))
        null = np.array(null)
        h = min(C.entropy(ul), C.entropy(vf))
        out.append({'excess': obs - null.mean(), 'excess_nmi': (obs - null.mean()) / h if h else 0.0,
                    'p': (1 + int(np.sum(null >= obs))) / (1 + B)})
    return {
        'N': int(n),
        'reps': n_rep,
        'excess_mean': float(np.mean([o['excess'] for o in out])),
        'excess_p2.5': float(np.quantile([o['excess'] for o in out], 0.025)),
        'excess_p97.5': float(np.quantile([o['excess'] for o in out], 0.975)),
        'excess_nmi_mean': float(np.mean([o['excess_nmi'] for o in out])),
        'detect_rate_p05': float(np.mean([o['p'] <= 0.05 for o in out])),
    }


def main():
    t0 = time.time()
    rng = np.random.Generator(np.random.PCG64(C.SEED + 777))
    out = {}
    for tp, fname in [('ZL', 'paragraphs_zl.jsonl'), ('IT', 'paragraphs_it.jsonl')]:
        pages = C.load_voynich_pages(B7 / fname)
        vocab = C.Vocab()
        RC.code_paragraphs([p for ps in pages.values() for p in ps], vocab)
        for page, paras in pages.items():
            for p in paras:
                p['_vocab'] = vocab
                p['_first_code'] = vocab(p['words'][0])
                p['_last_code'] = vocab(p['words'][-1])
        lut = C.LetterLUT({v: k for k, v in vocab.code.items()})
        sets = C.make_voynich_pair_sets(pages)
        out[tp] = {}
        for name in ['CHAIN', 'WI', 'LINE', 'ADJ']:
            out[tp][name] = subsample_excess(sets[name], lut, rng)
            print(tp, name, out[tp][name], flush=True)
    caesar = RC.parse_gutenberg(B7 / 'caesar_gallic_wars_latin.txt') + RC.parse_gutenberg(B7 / 'caesar_gallic_wars_V-VIII_latin.txt')
    augustine = RC.parse_gutenberg(B7 / 'augustine_confessiones_latin.txt')
    voc2 = C.Vocab()
    for name, paras in [('Caesar', caesar), ('Augustine', augustine)]:
        RC.code_paragraphs(paras, voc2)
        lut = C.LetterLUT({v: k for k, v in voc2.code.items()})
        sets = RC.single_block_sets(paras)
        out[name] = {}
        for ps_name in ['CHAIN', 'WI', 'LINE', 'ADJ']:
            out[name][ps_name] = subsample_excess(sets[ps_name], lut, rng)
            print(name, ps_name, out[name][ps_name], flush=True)
    with open(DATA / 'matched_comparison.json', 'w') as f:
        json.dump(out, f, indent=1)
    print('saved', time.time() - t0)


if __name__ == '__main__':
    main()
