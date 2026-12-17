"""Latin prose control for B7 (pre-registered in ../PRE-REGISTRATION.md).

Parses Project Gutenberg Latin prose, computes the same paragraph statistics
as analyze.py, and compares them with the Voynich values at matched word count
by subsampling whole paragraphs.
"""
import json
import re
import unicodedata
import collections
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / 'data'
SEED = 20261216
B = 1000
CLEAN = re.compile(r'[a-z]+')

TEXTS = [
    ('Caesar_GG_pooled', ['caesar_gallic_wars_latin.txt', 'caesar_gallic_wars_V-VIII_latin.txt']),
    ('Augustine_Confessiones', ['augustine_confessiones_latin.txt']),
]


def latin_tokens(line):
    line = line.lower()
    line = line.replace('\u00e6', 'ae').replace('\u0153', 'oe')
    line = unicodedata.normalize('NFKD', line)
    line = ''.join(c for c in line if not unicodedata.combining(c))
    return CLEAN.findall(line)


def parse_gutenberg(path):
    raw = path.read_text(encoding='utf-8', errors='replace')
    m1 = re.search(r'\*\*\* START OF[^\n]*\n', raw)
    m2 = re.search(r'\*\*\* END OF', raw)
    body = raw[m1.end():m2.start()] if m1 and m2 else raw
    blocks, cur = [], []
    for line in body.splitlines():
        if line.strip():
            cur.append(line)
        else:
            if cur:
                blocks.append(cur)
                cur = []
    if cur:
        blocks.append(cur)
    paragraphs = []
    for block in blocks:
        lines = [latin_tokens(ln) for ln in block]
        lines = [ln for ln in lines if ln]
        words = [w for ln in lines for w in ln]
        if len(words) < 20:
            continue
        paragraphs.append({'lines': lines, 'words': words})
    return paragraphs


def tvd(ca, cb):
    na, nb = sum(ca.values()), sum(cb.values())
    if not na or not nb:
        return float('nan')
    return 0.5 * sum(abs(ca.get(k, 0) / na - cb.get(k, 0) / nb) for k in set(ca) | set(cb))


def stats(paras):
    init, cont, fin, nonfin = (collections.Counter() for _ in range(4))
    total = collections.Counter()
    for p in paras:
        if p['words']:
            init[p['words'][0]] += 1
        for ln in p['lines'][1:]:
            cont[ln[0]] += 1
        if p['words']:
            fin[p['words'][-1]] += 1
        for ln in p['lines'][:-1]:
            nonfin[ln[-1]] += 1
        total.update(p['words'])
    rest = total.copy()
    for w, c in init.items():
        rest[w] -= c
    return {
        'n_paragraphs': len(paras),
        'n_words': sum(total.values()),
        'S1': tvd(init, cont),
        'S1b': tvd(init, rest),
        'S3': tvd(fin, nonfin),
        'fl_tvd': tvd(collections.Counter(w[0] for w in init.elements()),
                     collections.Counter(w[0] for w in cont.elements())),
        'words_per_para_cv': float(np.std([len(p['words']) for p in paras], ddof=1) /
                                  np.mean([len(p['words']) for p in paras])),
        'frac_1line': float(np.mean([len(p['lines']) == 1 for p in paras])),
        'frac_2line': float(np.mean([len(p['lines']) == 2 for p in paras])),
    }


def subsample_stats(paras, target_words, B=B, seed=SEED):
    """Draw whole paragraphs until the word count is closest to target."""
    rng = np.random.default_rng(seed)
    n = len(paras)
    lens = np.array([len(p['words']) for p in paras])
    out = collections.defaultdict(list)
    for _ in range(B):
        order = rng.permutation(n)
        cum, chosen = 0, []
        for i in order:
            if cum >= target_words:
                break
            chosen.append(i)
            cum += lens[i]
        if not chosen:
            continue
        st = stats([paras[i] for i in chosen])
        for k in ['S1', 'S1b', 'S3', 'fl_tvd', 'words_per_para_cv']:
            out[k].append(st[k])
    return {k: np.array(v) for k, v in out.items()}


def summarise(arr):
    return {'mean': float(arr.mean()), 'q025': float(np.quantile(arr, .025)),
            'q50': float(np.quantile(arr, .5)), 'q975': float(np.quantile(arr, .975))}


if __name__ == '__main__':
    voy = json.load(open(DATA / 'analysis_summary.json'))
    targets = {'ZL': voy['ZL']['n_words'], 'IT': voy['IT']['n_words']}
    result = {}
    for name, fns in TEXTS:
        paras = []
        for fn in fns:
            paras.extend(parse_gutenberg(DATA / fn))
        full = stats(paras)
        entry = {'files': fns, 'full': full}
        entry['subsamples'] = {}
        for tp, N in targets.items():
            sub = subsample_stats(paras, N)
            entry['subsamples'][tp] = {k: summarise(v) for k, v in sub.items()}
            for stat in ['S1', 'S1b', 'S3', 'fl_tvd', 'words_per_para_cv']:
                obs = (voy[tp]['lengths']['words_cv'] if stat == 'words_per_para_cv' else voy[tp][stat])
                q = entry['subsamples'][tp][stat]
                pos = ('within' if q['q025'] <= obs <= q['q975']
                       else 'above' if obs > q['q975'] else 'below')
                entry['subsamples'][tp][stat]['voynich'] = obs
                entry['subsamples'][tp][stat]['voynich_position'] = pos
        result[name] = entry
        print(name, json.dumps({k: v for k, v in full.items()}, indent=1))
        for tp in targets:
            print(' ', tp, {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv)
                               for kk, vv in entry['subsamples'][tp][k].items()}
                           for k in ['S1', 'S1b', 'S3']})
    with open(DATA / 'latin_control.json', 'w') as fh:
        json.dump(result, fh, indent=1)
