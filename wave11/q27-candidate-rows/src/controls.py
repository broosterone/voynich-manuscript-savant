"""Implementation controls: brute-force candidate enumeration and sampler check."""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import law

SEED = 20261216
rng = random.Random(SEED)
law_ = law()
rows = law_.rows
subs = law_.sub4

# Brute force: every one of the 52740 paths, indexed by produced form.
brute = defaultdict(list)
for ri, row in enumerate(rows):
    a, b, c, d = row
    for x in subs[0]:
        for y in subs[1]:
            for z in subs[2]:
                w = a + b + c + x + y + z + d or 'd'
                brute[w].append((ri, x, y, z))
assert sum(len(v) for v in brute.values()) == 52740
forms = list(law_.cand)
sample = rng.sample(forms, 500)
mismatch = 0
for w in sample:
    got = sorted((r, x, y, z) for r, x, y, z, _ in law_.cand[w])
    exp = sorted(brute[w])
    if got != exp:
        mismatch += 1
# also check all forms have the same row/path support
full_mismatch = sum(1 for w in forms if sorted((r, x, y, z) for r, x, y, z, _ in law_.cand[w]) != sorted(brute[w]))

# Sampler check: exact probability of the 100 most probable forms vs 200k draws.
weights = {w: sum(c[4] for c in cand) for w, cand in law_.cand.items()}
total = sum(weights.values())
top = sorted(weights, key=weights.get, reverse=True)[:100]
counts = Counter()
N = 200000
# sample rows by count, then sub4
row_cum = []
acc = 0
for n in law_.row_counts:
    acc += n
    row_cum.append(acc)
row_total = acc
sub_keys = [list(d) for d in subs]
sub_cum = []
for d in subs:
    acc = 0
    cum = []
    for k, v in d.items():
        acc += v
        cum.append(acc)
    sub_cum.append(cum)


def pick(keys, cum):
    r = rng.random() * cum[-1]
    for k, c in zip(keys, cum):
        if r < c:
            return k
    return keys[-1]


for _ in range(N):
    r = rng.random() * row_total
    row = None
    for rr, c in zip(rows, row_cum):
        if r < c:
            row = rr
            break
    a, b, c, d = row
    w = a + b + c + pick(sub_keys[0], sub_cum[0]) + pick(sub_keys[1], sub_cum[1]) + pick(sub_keys[2], sub_cum[2]) + d or 'd'
    if w in top:
        counts[w] += 1
max_diff = 0
for w in top:
    p = weights[w] / total
    max_diff = max(max_diff, abs(counts[w] / N - p))
out = {
    "brute_force_forms_checked": 500,
    "brute_force_mismatches": mismatch,
    "brute_force_all_forms_mismatches": full_mismatch,
    "sampler_draws": N,
    "sampler_top100_max_abs_diff": max_diff,
    "sampler_top100_max_se": max(( (weights[w]/total*(1-weights[w]/total)/N) ** 0.5 for w in top)),
}
Path('data/controls.json').write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
