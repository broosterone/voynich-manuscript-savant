"""Null-side quantities only: expected matches for isolated signs and the LCS null
for the key-like sequence.  Uses the text initial distribution and the sign
multiset, never the observed sign-to-text pairing."""
import sys, random, collections
sys.path.insert(0, 'src')
from parse_ivtff import read_ivtff, page_loci

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
IT = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt'
SIGNS = ['s', 'd', 'q', 's', 'o', 'l', 'k', 'r', 's']


def lcs(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


for name, path in (('ZL', ZL), ('IT', IT)):
    loci = read_ivtff(path)
    prose = [w for l in page_loci(loci, 'f76r') if l['klass'].startswith('P') for w in l['words']]
    ini = [w[0] for w in prose if w]
    freq = collections.Counter(ini)
    n = len(ini)
    p_each = [freq.get(s, 0) / n for s in SIGNS]
    mean = sum(p_each)
    pmf = [1.0]
    for p in p_each:
        new = [0.0] * (len(pmf) + 1)
        for i, v in enumerate(pmf):
            new[i] += v * (1 - p)
            new[i + 1] += v * p
        pmf = new
    print(name, 'n words', n, 'expected matches', round(mean, 3), flush=True)
    print('  P(k>=4)=%.5f P(k>=5)=%.5f P(k>=6)=%.5f P(k>=7)=%.6f' % tuple(sum(pmf[k:]) for k in (4, 5, 6, 7)), flush=True)
    rng = random.Random(11)
    null = []
    for _ in range(20000):
        perm = SIGNS[:]
        rng.shuffle(perm)
        null.append(lcs(perm, ini))
    cnt = collections.Counter(null)
    tot = len(null)
    for k in range(4, 10):
        print('  LCS null P(>=%d)=%.5f' % (k, sum(v for kk, v in cnt.items() if kk >= k) / tot), flush=True)
