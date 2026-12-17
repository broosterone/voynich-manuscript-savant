"""Descriptive family composition by bucket (covered vs clear), ZL/IT."""
import sys
sys.path.insert(0, 'src')
import numpy as np
from q17lib import FAMILY, attach_counts, build_sites, load_rows

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
for name, fn in [('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')]:
    ds = attach_counts(build_sites(load_rows(f'{DATA}/{fn}', name)))
    C = np.zeros((2, 4))
    for d in ds:
        C[0] += d['n0']
        C[1] += d['n1']
    print(f'== {name}: {len(ds)} sites; covered {int(C[0].sum())}, clear {int(C[1].sum())}')
    print('member  covered  clear  clear_share  covered_share  odds_ratio')
    for j, m in enumerate(FAMILY):
        rest0, rest1 = C[0].sum() - C[0, j], C[1].sum() - C[1, j]
        orr = (C[1, j] * rest0) / max(1e-9, (C[0, j] * rest1))
        print(f'{m}  {int(C[0,j])}  {int(C[1,j])}  {C[1,j]/C[1].sum():.4f}  {C[0,j]/C[0].sum():.4f}  {orr:.3f}')
    # p f share among the four
    for b in (0, 1):
        print('  p+f share bucket', b, round((C[b,2]+C[b,3])/C[b].sum(), 4))
