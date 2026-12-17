"""Diagnostics: (F) within-page junction invariance, null-mean variation of S2."""
import sys
import numpy as np

sys.path.insert(0, 'src')
from ivtff import parse_pages
from lib import split_glyphs, mi, delta, encode, SEED
from analyze import load, s1_pairs, s2_pairs, reorder, Q13_SEQ

ids, page_lines, fg, lg, k = load()
rng = np.random.default_rng(SEED)

# F: within-page junction multiset identical under a reordering
def within_page_pairs(order):
    out = []
    for p in order:
        li = page_lines[p]
        for i in range(len(li) - 1):
            out.append((int(lg[li[i]]), int(fg[li[i + 1]])))
    return sorted(out)

o1 = list(ids)
o2 = reorder(ids, Q13_SEQ)
w1, w2 = within_page_pairs(o1), within_page_pairs(o2)
print('within-page junction multiset identical after Q13 reorder:', w1 == w2, len(w1))

# S2 null-mean variation over 200 random page permutations, 199 nulls each
devs = []
for _ in range(200):
    order = list(rng.permutation(ids))
    a, b = s2_pairs(order, page_lines, fg, lg)
    d = delta(a, b, k, 199, rng)
    devs.append(d['null_mean'])
devs = np.array(devs)
print('S2 null mean over permutations: mean %.5f sd %.5f min %.5f max %.5f' % (devs.mean(), devs.std(), devs.min(), devs.max()))

# S1 null-mean variation, 100 permutations
devs1 = []
for _ in range(100):
    order = list(rng.permutation(ids))
    a, b = s1_pairs(order, page_lines, fg, lg)
    d = delta(a, b, k, 99, rng)
    devs1.append(d['null_mean'])
devs1 = np.array(devs1)
print('S1 null mean over permutations: mean %.6f sd %.6f min %.6f max %.6f' % (devs1.mean(), devs1.std(), devs1.min(), devs1.max()))
