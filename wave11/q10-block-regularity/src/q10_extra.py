"""Supplementary descriptive numbers for Q10 (not part of the pre-registered grid)."""
import json, random, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'src'))
import voynich_parse as vp

blocks, _ = vp.paragraph('ZL')
sizes = [len(b) for b in blocks]
cuts = [sum(sizes[:i]) for i in range(1, 10)]
zl = [r['reading'] for b in blocks for r in b]
it = [r['reading'] for b in vp.paragraph('IT')[0] for r in b]
Lz = [len(vp.atoms(x)) for x in zl]
Li = [len(vp.atoms(x)) for x in it]

def sums(v):
    b = [0] + cuts + [len(v)]
    return [sum(v[b[i]:b[i + 1]]) for i in range(10)]

random.seed(1010)
Rs = Counter()
for _ in range(20000):
    v = Lz[:]
    random.shuffle(v)
    t = [s for s, n in zip(sums(v), sizes) if n == 3]
    Rs[max(t) - min(t)] += 1
n = sum(Rs.values())

random.seed(2026)
N = 100000
p_perm = sum(max(Counter(sums(random.sample(Lz, len(Lz)))).values()) >= 4 for _ in range(N)) / N
p_rand = 0
for _ in range(N):
    c = sorted(random.sample(range(1, len(Lz)), 9))
    b = [0] + c + [len(Lz)]
    if max(Counter([sum(Lz[b[i]:b[i + 1]]) for i in range(10)]).values()) >= 4:
        p_rand += 1
p_rand /= N

extra = dict(
    permutation_p_T4_100k_seed2026=p_perm,
    random_cut_p_T4_100k_seed2026=p_rand,
    range_null=dict(P_R_le_1=sum(v for k, v in Rs.items() if k <= 1) / n, P_R_le_2=sum(v for k, v in Rs.items() if k <= 2) / n),
    line_diff_ZL_IT=[(i + 1, a, b) for i, (a, b) in enumerate(zip(Lz, Li)) if a != b],
    total_atoms=dict(ZL=sum(Lz), IT=sum(Li)),
    per_line_rate=[round(sum(Lz[sum(sizes[:i]):sum(sizes[:i + 1])]) / sizes[i], 2) for i in range(10)],
)
(HERE / 'data' / 'extra.json').write_text(json.dumps(extra, indent=2) + '\n')
print(json.dumps(extra, indent=2))
