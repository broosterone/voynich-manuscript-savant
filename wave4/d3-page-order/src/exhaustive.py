"""D3: exhaustive singulion permutations within Quire 13 (120) and Quire 20 (720).
For each bifolium permutation compute S2 (page junctions inside the quire) and S1
(all line junctions of the quire), Delta with 999 nulls. Rank the paper's sequence."""
import itertools
import json
import sys

import numpy as np

sys.path.insert(0, 'src')
from ivtff import parse_pages
from lib import split_glyphs, mi, delta, encode, SEED

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
NPERM = 999
Q13_SEQ = [(77, 82), (78, 81), (75, 84), (76, 83), (79, 80)]
Q20_SEQ = [(105, 114), (104, 115), (106, 113), (107, 112), (108, 111), (103, 116)]


def load():
    pages = parse_pages(ZL)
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
    return page_lines, fg, lg, max(kf, kl)


def order_of(seq):
    out = []
    for p, q in seq:
        out += [f'f{p}r', f'f{p}v', f'f{q}r', f'f{q}v']
    return out


def within(order, page_lines, fg, lg, k, rng):
    nonempty = [p for p in order if page_lines[p]]
    a2 = np.array([lg[page_lines[p][-1]] for p in nonempty[:-1]])
    b2 = np.array([fg[page_lines[q][0]] for q in nonempty[1:]])
    s2 = delta(a2, b2, k, NPERM, rng)
    li = np.array([i for p in order for i in page_lines[p]], dtype=np.int64)
    s1 = delta(lg[li[:-1]], fg[li[1:]], k, NPERM, rng)
    return s2, s1


def main():
    page_lines, fg, lg, k = load()
    out = {}
    for name, seq in (('Q13', Q13_SEQ), ('Q20', Q20_SEQ)):
        rng = np.random.default_rng(SEED)
        paper = order_of(seq)
        vals = []
        for perm in itertools.permutations(seq):
            s2, s1 = within(order_of(perm), page_lines, fg, lg, k, rng)
            vals.append({'perm': [list(x) for x in perm],
                         'S2_delta': s2['delta'], 'S1_delta': s1['delta'],
                         'S2_mi': s2['mi_obs'], 'S1_mi': s1['mi_obs']})
        s2s = np.array([v['S2_delta'] for v in vals])
        s1s = np.array([v['S1_delta'] for v in vals])
        pi = next(i for i, v in enumerate(vals) if v['perm'] == [list(x) for x in seq])
        out[name] = {
            'n_perms': len(vals),
            'S2_paper': vals[pi]['S2_delta'],
            'S2_rank': int((s2s > vals[pi]['S2_delta']).sum() + 1),
            'S2_pct': float((s2s < vals[pi]['S2_delta']).mean() * 100),
            'S2_q95': float(np.quantile(s2s, 0.95)), 'S2_q975': float(np.quantile(s2s, 0.975)),
            'S2_mean': float(s2s.mean()), 'S2_sd': float(s2s.std()),
            'S2_max': float(s2s.max()), 'S2_min': float(s2s.min()),
            'S1_paper': vals[pi]['S1_delta'],
            'S1_rank': int((s1s > vals[pi]['S1_delta']).sum() + 1),
            'S1_pct': float((s1s < vals[pi]['S1_delta']).mean() * 100),
            'S1_q95': float(np.quantile(s1s, 0.95)),
            'S1_mean': float(s1s.mean()), 'S1_sd': float(s1s.std()),
        }
        out[name]['all_S2'] = [round(v, 6) for v in s2s.tolist()]
        out[name]['all_S1'] = [round(v, 6) for v in s1s.tolist()]
        print(name, {kk: out[name][kk] for kk in out[name] if not kk.startswith('all_')})
    with open('data/results_exhaustive.json', 'w') as fh:
        json.dump(out, fh, indent=1)


if __name__ == '__main__':
    main()
