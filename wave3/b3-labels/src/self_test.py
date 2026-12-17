#!/usr/bin/env python3
"""Known-answer controls for the B3 shuffle test machinery.

Three synthetic corpora with a known answer:

  iid          tokens drawn i.i.d. from a small vocabulary: no genuine
               page association, so the shuffle p-value should be
               roughly uniform (not systematically small).
  reuse        an iid corpus in which one token per page is copied to
               another page: genuine cross-page reuse, so the
               one-sided p (greater) should be small.
  page_spec    each page draws from its own private vocabulary:
               genuine page specificity, so the one-sided p (greater)
               should be close to 1 (the observed direction is a
               depletion, as in the real data).
"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shuffle_test import run  # noqa: E402

VOCAB = [f'w{i}' for i in range(40)]


def make_iid(rng, n_pages=30, page_sizes=(0, 2, 5, 10, 20)):
    pages = []
    for i in range(n_pages):
        size = rng.choice(page_sizes)
        toks = [rng.choice(VOCAB) for _ in range(size)]
        pages.append((f'p{i}', 'herbal', toks))
    return pages


def make_reuse(rng):
    # unique filler plus one 'X' on every non-empty page: the pool contains
    # many X copies, but their observed spread over pages is maximal, so
    # E (repeat-pages) must reject while R (>=2 pages) has no power.
    pages = []
    for i in range(30):
        size = rng.choice((0, 2, 5, 10, 20))
        toks = [f'u{i}_{k}' for k in range(size)]
        if toks:
            toks.append('X')
        pages.append((f'p{i}', 'herbal', toks))
    return pages


def make_page_spec(rng, n_pages=30):
    pages = []
    for i in range(n_pages):
        size = rng.choice((0, 2, 5, 10, 20))
        private = [f'p{i}x{k}' for k in range(max(3, size))]
        toks = [rng.choice(private) for _ in range(size)]
        pages.append((f'q{i}', 'herbal', toks))
    return pages


def main():
    print('iid corpus, 20 seeds (p-values should be ~uniform):')
    ps = []
    for seed in range(20):
        rng = random.Random(1000 + seed)
        r = run(make_iid(rng), n_perm=2000, seed=seed)
        ps.append(r['R']['p_value'])
    print('  R p-values:', ' '.join(f'{p:.2f}' for p in ps))
    print(f'  fraction < 0.05: {sum(p < 0.05 for p in ps)}/20')

    print('reuse corpus (expect small p for E, no power for R):')
    for seed in range(5):
        rng = random.Random(2000 + seed)
        r = run(make_reuse(rng), n_perm=2000, seed=seed)
        print(f"  seed {seed}: R obs={r['R']['observed']} null={r['R']['null_mean']:.1f} p={r['R']['p_value']:.4f} | "
              f"E obs={r['E']['observed']} null={r['E']['null_mean']:.1f} p={r['E']['p_value']:.4f}")

    print('page-specific corpus (expect p near 1 for R):')
    for seed in range(5):
        rng = random.Random(3000 + seed)
        r = run(make_page_spec(rng), n_perm=2000, seed=seed)
        print(f"  seed {seed}: R obs={r['R']['observed']} null={r['R']['null_mean']:.1f} p={r['R']['p_value']:.4f}")


if __name__ == '__main__':
    main()
