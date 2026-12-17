"""Exploratory addenda for B7 (NOT pre-registered; labelled as such in REPORT.md).

1. CV of paragraph word counts under the pre-registered boundary shuffle (C1).
2. Global boundary shuffle (ignores page structure) for ZL, and the same global
   shuffle on the Latin Caesar corpus, to contextualise the Latin comparison.
"""
import json
import collections
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / 'data'
SEED = 20261216


def load_paras(tp):
    return [json.loads(l) for l in open(DATA / f'paragraphs_{tp.lower()}.jsonl')]


def pools_of(paras):
    pages = collections.OrderedDict()
    for p in paras:
        pages.setdefault(p['page'], []).append(p)
    return [{'lines': [ln for p in ps for ln in p['lines']],
             'lengths': [p['n_lines'] for p in ps]} for ps in pages.values()]


def block_word_lengths(lines, lengths):
    out = []
    i = 0
    for L in lengths:
        out.append(sum(len(ln) for ln in lines[i:i + L]))
        i += L
    return out


def cv(a):
    a = np.asarray(a, dtype=float)
    return float(a.std(ddof=1) / a.mean())


def page_shuffle_cv(pools, B=1000, seed=SEED):
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(B):
        all_blocks = []
        for pool in pools:
            lines, k, n = pool['lines'], len(pool['lengths']), len(pool['lines'])
            if k == 1:
                lengths = [n]
            else:
                cuts = np.sort(rng.choice(np.arange(1, n), size=k - 1, replace=False))
                lengths = np.diff(np.concatenate(([0], cuts, [n]))).tolist()
            all_blocks.extend(block_word_lengths(lines, lengths))
        vals.append(cv(all_blocks))
    return np.array(vals)


def global_shuffle_S1(lines, k, B=1000, seed=SEED):
    """Boundary shuffle over one pool; returns null S1 values."""
    rng = np.random.default_rng(seed)
    n = len(lines)
    vals = []
    for _ in range(B):
        cuts = np.sort(rng.choice(np.arange(1, n), size=k - 1, replace=False))
        bounds = np.concatenate(([0], cuts, [n]))
        init, cont = collections.Counter(), collections.Counter()
        for s, e in zip(bounds[:-1], bounds[1:]):
            block = lines[s:e]
            for ln in block:
                if ln:
                    init[ln[0]] += 1
                    break
            for ln in block[1:]:
                if ln:
                    cont[ln[0]] += 1
        na, nb = sum(init.values()), sum(cont.values())
        vals.append(0.5 * sum(abs(init.get(x, 0) / na - cont.get(x, 0) / nb)
                             for x in set(init) | set(cont)))
    return np.array(vals)


if __name__ == '__main__':
    out = {}
    for tp in ['ZL', 'IT']:
        paras = load_paras(tp)
        pools = pools_of(paras)
        obs_cv = cv([p['n_words'] for p in paras])
        null_cv = page_shuffle_cv(pools)
        lines = [ln for pool in pools for ln in pool['lines']]
        null_glob = global_shuffle_S1(lines, len(paras))
        out[tp] = {
            'cv_words_observed': obs_cv,
            'cv_words_null_mean': float(null_cv.mean()),
            'cv_words_null_q95': float(np.quantile(null_cv, .95)),
            'S1_global_null_mean': float(null_glob.mean()),
            'S1_global_null_q95': float(np.quantile(null_glob, .95)),
            'S1_observed': None,  # filled below from analysis summary
        }
    voy = json.load(open(DATA / 'analysis_summary.json'))
    for tp in ['ZL', 'IT']:
        out[tp]['S1_observed'] = voy[tp]['S1']

    # Latin global shuffle: Caesar pooled
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from latin_control import parse_gutenberg, stats
    caesar = []
    for fn in ['caesar_gallic_wars_latin.txt', 'caesar_gallic_wars_V-VIII_latin.txt']:
        caesar.extend(parse_gutenberg(DATA / fn))
    lines = [ln for p in caesar for ln in p['lines']]
    st = stats(caesar)
    null_glob = global_shuffle_S1(lines, len(caesar))
    out['Caesar_GG_pooled'] = {
        'S1_observed': st['S1'],
        'S1_global_null_mean': float(null_glob.mean()),
        'S1_global_null_q95': float(np.quantile(null_glob, .95)),
        'cv_words_observed': st['words_per_para_cv'],
    }
    with open(DATA / 'addendum.json', 'w') as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))
