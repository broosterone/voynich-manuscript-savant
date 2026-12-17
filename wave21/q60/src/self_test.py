"""Synthetic known-answer controls for the Q60 machinery (pre-registered in section 8).

N1 null        : tokens i.i.d. from the pooled character distribution.
N2 page style  : each page has its own character distribution, kind-independent.
P1 planted     : each kind has its own character distribution.

Each control keeps the real page/kind/length structure and runs D1-C1, D1-C2 and D2
with B = 999, alpha = 0.05. R1 splits container tokens at random into two pseudo-kinds.
"""
import json
from collections import Counter

import numpy as np

from q60lib import (B_CONTROL, CONTRASTS, KIND_LIST, by_page, d1_pages, d1_prepare,
                    d1_stat, d2_test, load_occurrences, mixed_pages)

ROOT = '/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave21/q60'
INPUT = ROOT + '/data/input_label_occurrences.csv'


def pooled_chars(occ):
    c = Counter()
    for o in occ:
        c.update(o['token'])
    total = sum(c.values())
    return {ch: v / total for ch, v in c.items()}


def synth_occurrences(occ, mode, rng):
    """Same page/kind/length slots, regenerated tokens."""
    pooled = pooled_chars(occ)
    alphabet = sorted(pooled)
    pv = np.array([pooled[ch] for ch in alphabet])
    pv = pv / pv.sum()
    page_dist = {}
    kind_dist = {}
    if mode == 'page':
        for p in {o['page'] for o in occ}:
            page_dist[p] = rng.dirichlet(np.ones(len(alphabet)))
    if mode == 'kind':
        for k in KIND_LIST:
            kind_dist[k] = rng.dirichlet(np.ones(len(alphabet)))
    out = []
    for o in occ:
        n = len(o['token'])
        if mode == 'null':
            pr = pv
        elif mode == 'page':
            pr = page_dist[o['page']]
        elif mode == 'kind':
            pr = kind_dist[o['kind']]
        s = ''.join(rng.choice(alphabet, size=n, p=pr))
        out.append(dict(o, token=s))
    return out


def run_battery(occ, B=B_CONTROL, seed=0):
    mix = mixed_pages(occ)
    res = {}
    for ka, kb in CONTRASTS:
        pages = d1_pages(mix, ka, kb)
        prep = d1_prepare(occ, pages, ka, kb)
        res[f'D1_{ka}_{kb}'] = d1_stat(prep, B=B, seed=seed + 1)['p_greater']
    res['D2'] = d2_test(occ, list(mix), B=B, seed=seed + 2)['p_less']
    return res


def main():
    out = {}
    n_seeds = 100
    for tr in ['ZL', 'IT']:
        occ = load_occurrences(INPUT, tr)
        out[tr] = {}
        for mode in ['null', 'page', 'kind']:
            rng = np.random.default_rng(12345)
            rej = Counter()
            pvals = []
            for sd in range(n_seeds):
                syn = synth_occurrences(occ, mode, rng)
                res = run_battery(syn, seed=sd)
                for k, p in res.items():
                    rej[k] += int(p < 0.05)
                    pvals.append((k, p))
            out[tr][mode] = {k: rej[k] / n_seeds for k in rej}
            print(tr, mode, out[tr][mode], flush=True)
        # R1 in-data negative control: random splits of container tokens
        d = by_page(occ)
        pages = [p for p, xs in d.items() if sum(1 for x in xs if x['kind'] == 'container') >= 2]
        rej = 0
        rng = np.random.default_rng(999)
        for sd in range(100):
            synth = []
            for x in occ:
                if x['kind'] == 'container' and x['page'] in pages:
                    synth.append(dict(x, kind='A' if rng.random() < 0.5 else 'B'))
                else:
                    synth.append(dict(x))
            prep = d1_prepare(synth, pages, 'A', 'B')
            p = d1_stat(prep, B=B_CONTROL, seed=sd)['p_greater']
            rej += int(p < 0.05)
        out[tr]['R1_container_split'] = rej / 100
        print(tr, 'R1', out[tr]['R1_container_split'], flush=True)
    with open(ROOT + '/data/self_test_results.json', 'w') as f:
        json.dump(out, f, indent=1)


if __name__ == '__main__':
    main()
