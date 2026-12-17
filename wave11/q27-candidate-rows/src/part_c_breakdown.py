"""Exploratory breakdown of the multi-row ZL cases (length, empty MAP boundaries)."""
import csv
from collections import defaultdict

rows = list(csv.DictReader(open('data/part_c_extra_tokens.csv')))
by_len = defaultdict(lambda: [0, 0, 0])  # n, map hits, map with boundary
empty = sum(1 for r in rows if not r['map_b'])
for r in rows:
    L = len(r['word'])
    hit = any(int(p) in [int(b) for b in r['map_b'].split('|') if b] for p in r['seps'].split('|'))
    by_len[L][0] += 1
    by_len[L][1] += hit
    by_len[L][2] += bool(r['map_b'])
print('cases', len(rows), 'MAP row without internal boundary:', empty)
for L in sorted(by_len):
    n, h, nb = by_len[L]
    print('len %2d: n=%3d map_hits=%3d cases_with_boundary=%3d' % (L, n, h, nb))
