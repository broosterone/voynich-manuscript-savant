"""Q50 C2: base rate of the C&J motif among the 60 masked windows and the
number of further windows a prediction would need (PRE-REGISTRATION.md)."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(ROOT / 'data/codex/features.csv')))
assert len(rows) == 60, len(rows)

nC = sum(1 for r in rows if r['C'] == '1')
nJ = sum(1 for r in rows if r['J'] == '1')
nCJ = sum(1 for r in rows if r['C'] == '1' and r['J'] == '1')

def P(k):
    v = 1.0
    for i in range(k):
        v *= (nCJ - i) / (60 - i)
    return v

ALPHA = 0.0125
k_min = None
for k in range(1, 10):
    if P(k) < ALPHA:
        k_min = k
        break

out = {
    'n_windows': 60,
    'C_both_present': nC,
    'J_both_present': nJ,
    'C_and_J_both_present': nCJ,
    'p_CJ': nCJ / 60,
    'P_k': {k: P(k) for k in range(1, 7)},
    'alpha_per_feature': ALPHA,
    'k_min_for_alpha': k_min,
    'okchdy_windows': [r['locus'] for r in rows if r['word'] in ('okchdy',) ],
    'note': 'features.csv consensus columns: 1 = both masked readers present, ? = uncertain/one',
}
json.dump(out, open(ROOT / 'data/base_rate.json', 'w'), indent=2)
print(json.dumps(out, indent=2))
