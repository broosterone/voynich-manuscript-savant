"""Q50 D1-D3: descriptive inventories (no claim).
D1 okchd-stem near variants in L loci; D2 oXchdy family in L loci;
D3 label share of okchdy against frequency-matched word types (ZL).
"""
import csv, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ivtff import parse

CORPUS = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
ROOT = Path(__file__).resolve().parents[1]
TARGET = 'okchdy'
FAMILY = re.compile(r'^o.chdy$')


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = cur
    return prev[-1]


out = {}
for name, tag in [('ZL3b-n.txt', 'ZL'), ('IT2a-n.txt', 'IT')]:
    loci = parse(CORPUS / name)
    d1 = [(l['locus'], l['type'] + l['qual'], t)
          for l in loci if l['type'] == 'L' for t in l['tokens']
          if 'okchd' in t or lev(t, TARGET) <= 2]
    d1 = [x for x in d1 if x[2] != TARGET]
    d2 = [(l['locus'], l['type'] + l['qual'], t)
          for l in loci if l['type'] == 'L' for t in l['tokens'] if FAMILY.match(t)]
    out[f'D1_near_variants_L_{tag}'] = d1
    out[f'D2_family_L_{tag}'] = d2

# D3 label share in ZL
loci = parse(CORPUS / 'ZL3b-n.txt')
total_tokens = sum(len(l['tokens']) for l in loci)
label_tokens = sum(len(l['tokens']) for l in loci if l['type'] == 'L')
n_w = Counter()
l_w = Counter()
for l in loci:
    for t in l['tokens']:
        n_w[t] += 1
        if l['type'] == 'L':
            l_w[t] += 1
n0, l0 = n_w[TARGET], l_w[TARGET]
pL = label_tokens / total_tokens
# one-sided binomial tail
p_binom = sum(math.comb(n0, x) * pL**x * (1 - pL)**(n0 - x) for x in range(l0, n0 + 1))
band = [t for t in n_w if 22 <= n_w[t] <= 33 and t != TARGET]
shares = sorted(l_w[t] / n_w[t] for t in band)
share0 = l0 / n0
below = sum(1 for s in shares if s < share0)
pct = 100 * below / len(shares) if shares else float('nan')
out['D3'] = {
    'total_tokens': total_tokens, 'label_tokens': label_tokens, 'p_label_token': pL,
    'okchdy_n': n0, 'okchdy_label': l0, 'okchdy_share': share0,
    'binom_tail_p': p_binom,
    'band_22_33_types': len(band), 'band_percentile_of_okchdy': pct,
    'band_shares_sample': shares[:5] + ['...'] + shares[-5:],
}
json.dump(out, open(ROOT / 'data/descriptives_q50.json', 'w'), indent=2, ensure_ascii=False)
print(json.dumps(out['D3'], indent=2))
print('D1 ZL count', len(out['D1_near_variants_L_ZL']), '| D1 IT count', len(out['D1_near_variants_L_IT']))
print('D2 ZL', len(out['D2_family_L_ZL']), '| D2 IT', len(out['D2_family_L_IT']))
