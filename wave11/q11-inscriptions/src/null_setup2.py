"""Null for the key-like sequence as a contiguous acrostic: longest common
substring with the word-initial string of f76r, under permutations of the sign
multiset.  Null-side only."""
import sys, random, collections
sys.path.insert(0, 'src')
from parse_ivtff import read_ivtff, page_loci

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
IT = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt'
SIGNS = ['s', 'd', 'q', 's', 'o', 'l', 'k', 'r', 's']


def lcsubstr(a, b):
    best = 0
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            v = prev[j] + 1 if x == y else 0
            cur.append(v)
            if v > best:
                best = v
        prev = cur
    return best


for name, path in (('ZL', ZL), ('IT', IT)):
    loci = read_ivtff(path)
    ini = ''.join(w[0] for l in page_loci(loci, 'f76r') if l['klass'].startswith('P') for w in l['words'] if w)
    rng = random.Random(12)
    cnt = collections.Counter()
    N = 20000
    for _ in range(N):
        perm = SIGNS[:]
        rng.shuffle(perm)
        cnt[lcsubstr(''.join(perm), ini)] += 1
    print(name, 'initial string length', len(ini), flush=True)
    for k in range(2, 8):
        print('  LCSubstr null P(>=%d)=%.5f' % (k, sum(v for kk, v in cnt.items() if kk >= k) / N), flush=True)
