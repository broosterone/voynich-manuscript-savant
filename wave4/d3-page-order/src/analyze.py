"""D3: recompute order-dependent measurements under the Layfield & Davis 2026
singulion reordering and quantify the page-order permutation bound."""
import itertools
import json
import sys

import numpy as np

sys.path.insert(0, 'src')
from ivtff import parse_pages
from lib import split_glyphs, mi, delta, encode, SEED

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
NPERM = 999

# Paper Table 14 sequences (bifolia, p|q read as p.r p.v q.r q.v)
Q13_SEQ = [(77, 82), (78, 81), (75, 84), (76, 83), (79, 80)]
Q20_SEQ = [(105, 114), (104, 115), (106, 113), (107, 112), (108, 111), (103, 116)]


def load():
    pages = parse_pages(ZL)
    ids = [p for p, _ in pages]
    first_g, last_g = [], []
    page_lines = {}
    for pid, lines in pages:
        idxs = []
        for toks in lines:
            idxs.append(len(first_g))
            first_g.append(split_glyphs(toks[0])[0])
            last_g.append(split_glyphs(toks[-1])[-1])
        page_lines[pid] = idxs
    fg, kf = encode(first_g)
    lg, kl = encode(last_g)
    k = max(kf, kl)
    return ids, page_lines, fg, lg, k


def line_seq(order, page_lines):
    out = []
    for p in order:
        out.extend(page_lines[p])
    return np.array(out, dtype=np.int64)


def s1_pairs(order, page_lines, fg, lg):
    li = line_seq(order, page_lines)
    return lg[li[:-1]], fg[li[1:]]


def s2_pairs(order, page_lines, fg, lg):
    nonempty = [p for p in order if page_lines[p]]
    a = [lg[page_lines[p][-1]] for p in nonempty[:-1]]
    b = [fg[page_lines[q][0]] for q in nonempty[1:]]
    return np.array(a), np.array(b)


def s1_mi(order, page_lines, fg, lg, k):
    a, b = s1_pairs(order, page_lines, fg, lg)
    return mi(a, b, k)


def s2_mi(order, page_lines, fg, lg, k):
    a, b = s2_pairs(order, page_lines, fg, lg)
    return mi(a, b, k)


def reorder(ids, seq):
    """Replace the pages of one quire by the singulion sequence."""
    pages = []
    for p, q in seq:
        pages += [f'f{p}r', f'f{p}v', f'f{q}r', f'f{q}v']
    qset = set(pages)
    # the quire pages are exactly the original set (check in caller)
    out, i = [], 0
    while i < len(ids):
        if ids[i] in qset:
            while i < len(ids) and ids[i] in qset:
                i += 1
            out.extend(pages)
        else:
            out.append(ids[i])
            i += 1
    return out


def main():
    ids, page_lines, fg, lg, k = load()
    rng = np.random.default_rng(SEED)
    res = {'meta': {'pages': len(ids), 'lines': int(len(fg)), 'glyph_types': int(k),
                    'seed': SEED, 'nperm': NPERM}}

    # ---- baseline
    base = {}
    a, b = s1_pairs(ids, page_lines, fg, lg)
    base['S1'] = delta(a, b, k, NPERM, rng)
    a, b = s2_pairs(ids, page_lines, fg, lg)
    base['S2'] = delta(a, b, k, NPERM, rng)
    res['baseline'] = base

    # ---- variants
    q13 = {f'f{n}{s}' for p, q in Q13_SEQ for n in (p, q) for s in ('r', 'v')}
    q20 = {f'f{n}{s}' for p, q in Q20_SEQ for n in (p, q) for s in ('r', 'v')}
    present = set(ids)
    assert q13 <= present and q20 <= present, (q13 - present, q20 - present)
    orders = {'Q13': reorder(ids, Q13_SEQ), 'Q20': reorder(ids, Q20_SEQ)}
    both = reorder(reorder(ids, Q13_SEQ), Q20_SEQ)
    orders['both'] = both
    variants = {}
    for name, order in orders.items():
        v = {}
        a, b = s1_pairs(order, page_lines, fg, lg)
        v['S1'] = delta(a, b, k, NPERM, rng)
        a, b = s2_pairs(order, page_lines, fg, lg)
        v['S2'] = delta(a, b, k, NPERM, rng)
        variants[name] = v
    res['variants'] = variants

    # ---- permutation bound
    bound = {'S1': [], 'S2': []}
    nullcheck = []
    for i in range(10000):
        order = list(rng.permutation(ids))
        bound['S1'].append(s1_mi(order, page_lines, fg, lg, k))
        bound['S2'].append(s2_mi(order, page_lines, fg, lg, k))
        if i < 200:
            a, b = s2_pairs(order, page_lines, fg, lg)
            d = delta(a, b, k, 199, rng)
            nullcheck.append(d['null_mean'] - base['S2']['null_mean'])
    out = {}
    for s in ('S1', 'S2'):
        arr = np.array(bound[s])
        basev = base[s]['mi_obs']
        entry = {'mean': float(arr.mean()), 'sd': float(arr.std()),
                 'q01': float(np.quantile(arr, 0.01)), 'q99': float(np.quantile(arr, 0.99)),
                 'min': float(arr.min()), 'max': float(arr.max()),
                 'baseline': float(basev),
                 'baseline_pct': float((arr < basev).mean() * 100)}
        for name, v in variants.items():
            entry[name] = float(v[s]['mi_obs'])
            entry[name + '_pct'] = float((arr < v[s]['mi_obs']).mean() * 100)
        out[s] = entry
    res['bound'] = out
    res['null_mean_check_max_abs'] = float(np.max(np.abs(nullcheck)))

    with open('data/results_main.json', 'w') as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
