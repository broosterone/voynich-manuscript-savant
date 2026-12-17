"""Study 1: exact enumeration of R over multi-spelling repertoires on short sequences."""
import itertools, json, sys
sys.path.insert(0, 'src')
from repertoire import R_blocks

SPELL = ['x', 'y', 'z']
SETS = [s for k in (1, 2) for s in itertools.combinations(SPELL, k)]

def assignments(seq, rep):
    """All occurrence assignments of a sequence under repertoire rep, using every spelling
    of every letter that actually occurs."""
    present = set(seq)
    options = [rep[c] for c in seq]
    for choice in itertools.product(*options):
        used = {c: set() for c in present}
        for c, s in zip(seq, choice):
            used[c].add(s)
        if all(used[c] == set(rep[c]) for c in present):
            yield choice

rows = []  # (seq, ratio, base_ratio)
for seq in itertools.product('ab', repeat=5):
    base = R_blocks([list(seq)])[0]
    for ra in SETS:
        for rb in SETS:
            for choice in assignments(seq, {'a': ra, 'b': rb}):
                rows.append((seq, R_blocks([list(choice)])[0], base))

up = sum(r > b for _, r, b in rows)
down = sum(r < b for _, r, b in rows)
eq = sum(r == b for _, r, b in rows)
per_seq = {}
for seq in itertools.product('ab', repeat=5):
    rs = [r for s, r, b in rows if s == seq]
    per_seq[''.join(seq)] = dict(base=R_blocks([list(seq)])[0], min=min(rs), max=max(rs))
example = next(dict(seq=''.join(s), base=b, ratio=r) for s, r, b in rows if r > b)
summary = dict(cases=len(rows), sequences=32, above=up, equal=eq, below=down,
               min=min(r for _, r, _ in rows), max=max(r for _, r, _ in rows),
               example_increase=example,
               distinct_ratio_values=sorted(set(round(r, 6) for _, r, _ in rows)),
               per_sequence=per_seq)
json.dump(summary, open('data/study1_enum.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in summary.items() if k not in ('per_sequence', 'distinct_ratio_values')}, indent=1))
print('distinct ratio values:', len(summary['distinct_ratio_values']), summary['distinct_ratio_values'][:12])
