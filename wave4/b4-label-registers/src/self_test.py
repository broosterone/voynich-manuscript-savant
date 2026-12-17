"""Known-answer controls for the B4 register tests.

Runs the same permutation machinery as register_tests.py on synthetic
corpora with known structure, 20 seeds each, B=999 permutations:

1. independent - tokens i.i.d. from one shared pool, cell labels random
   with fixed sizes: neither test should reject at 0.05 often.
2. register_vocab - each register cell draws from its own pool (plus a
   few shared frequent tokens): Q1 must reject LOW.
3. register_reuse - repeated strings planted inside cells: Q2 must
   reject HIGH.

Run: python3 src/self_test.py
"""

import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from register_tests import run_test, SECTION_OF_REGISTER

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'data')
B = 999
SEEDS = list(range(20))

CELLS = []
for reg, sec in [('star', 'astronomical'), ('baigneuse', 'balneological'),
                 ('herbal', 'herbal'), ('pharma', 'pharmaceutical')]:
    for mode in ('alone', 'inline'):
        CELLS.append((f'{reg}|{mode}', sec))
CELL_SECTION = dict(CELLS)


def zipf_pool(rng, n=150, s=1.1):
    w = 1.0 / np.arange(1, n + 1) ** s
    return w / w.sum()


def gen_independent(rng, sizes):
    words = [f'w{i}' for i in range(150)]
    p = zipf_pool(rng)
    toks, cells = [], []
    for cell, n in sizes.items():
        toks += list(rng.choice(words, size=n, p=p))
        cells += [cell] * n
    return toks, cells


def gen_register_vocab(rng, sizes):
    words = [f'w{i}' for i in range(150)]
    p = zipf_pool(rng)
    toks, cells = [], []
    for k, (cell, n) in enumerate(sizes.items()):
        own = [f'{cell}_{i}' for i in range(40)]
        toks += list(rng.choice(own, size=max(0, n - 5)))
        toks += list(rng.choice(words, size=5, p=p))
        cells += [cell] * n
    return toks, cells


def gen_register_reuse(rng, sizes):
    toks, cells = [], []
    for cell, n in sizes.items():
        planted = [f'{cell}_rep{i}' for i in range(4)]
        body = [planted[i % 4] for i in range(n - 20)]
        filler = list(rng.choice([f'w{i}' for i in range(150)], size=min(20, n)))
        seq = body + list(filler)
        rng.shuffle(seq)
        toks += seq
        cells += [cell] * n
    return toks, cells


def main():
    base_sizes = {'star|alone': 60, 'star|inline': 10,
                  'baigneuse|alone': 30, 'baigneuse|inline': 30,
                  'herbal|alone': 20, 'herbal|inline': 60,
                  'pharma|alone': 220, 'pharma|inline': 5}
    results = defaultdict(list)
    for seed in SEEDS:
        rng = np.random.default_rng(1000 + seed)
        sizes = {c: base_sizes[c] for c in base_sizes}
        for name, gen in [('independent', gen_independent),
                          ('register_vocab', gen_register_vocab),
                          ('register_reuse', gen_register_reuse)]:
            toks, cells = gen(rng, sizes)
            pages = [f'p{i//10}' for i in range(len(toks))]
            res = run_test(toks, cells, pages, CELL_SECTION,
                           ['O_within', 'W'], seed=seed, B=B)
            results[name].append({'seed': seed,
                                  'p_low': res['O_within']['p_low'],
                                  'p_high': res['W']['p_high']})
    lines = []
    for name, rs in results.items():
        rej_low = sum(1 for r in rs if r['p_low'] < 0.05) / len(rs)
        rej_high = sum(1 for r in rs if r['p_high'] < 0.05) / len(rs)
        lines.append(f'{name}: Q1 reject-low {rej_low:.2f}, Q2 reject-high {rej_high:.2f} '
                     f'(20 seeds, B={B})')
    lines.append('expected: independent ~0.05/0.05; register_vocab Q1=1.00; '
                 'register_reuse Q2=1.00')
    text = '\n'.join(lines)
    with open(os.path.join(OUT, 'self_test_output.txt'), 'w') as fh:
        fh.write(text + '\n')
    print(text)


if __name__ == '__main__':
    main()
