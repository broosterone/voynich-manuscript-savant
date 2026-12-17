"""Q10 block regularity - pre-registered analysis (see PRE-REGISTRATION.md)."""
import csv, itertools, json, random, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'src'))
import voynich_parse as vp

OUT = HERE / 'data'
OUT.mkdir(exist_ok=True)
SEED = 1010
NDRAW = 10000

blocks, marks = vp.paragraph('ZL')
assert [len(b) for b in blocks] == [3, 2, 2, 3, 3, 3, 4, 3, 5, 1]
SIZES = [len(b) for b in blocks]
CUTS = [sum(SIZES[:i]) for i in range(1, len(SIZES))]  # [3,5,7,10,13,16,20,23,28]

def lines_of(edition):
    blocks, _ = vp.paragraph(edition)
    assert [len(b) for b in blocks] == SIZES
    return [r['reading'] for b in blocks for r in b]

RAW = {'ZL': lines_of('ZL'), 'IT': lines_of('IT')}

def words_count(line, split_commas=False):
    parts = [p for p in line.replace('<%>', '').replace('<$>', '').split('.')]
    out = []
    for p in parts:
        out.extend([q for q in p.split(',') if q] if split_commas else ([p] if p else []))
    return len(out)

def punct_count(line):
    s = line.replace('<%>', '').replace('<$>', '')
    return sum(s.count(c) for c in '.,')

def gc_count(line):
    s = line.replace('<%>', '').replace('<$>', '')
    return sum(ch.isalnum() for ch in s)

def atom_len(line):
    return len(vp.atoms(line))

def grouped_len(line):
    return len(vp.grouped(vp.atoms(line)))

UNIT_FUNCS = {
    'U01': ('ZL atoms (base)', 'ZL', atom_len),
    'U02': ('IT atoms', 'IT', atom_len),
    'U03': ('ZL grouped units', 'ZL', grouped_len),
    'U04': ('IT grouped units', 'IT', grouped_len),
    'U05': ('ZL words (split at .)', 'ZL', lambda l: words_count(l)),
    'U06': ('IT words (split at .)', 'IT', lambda l: words_count(l)),
    'U07': ('ZL atoms + mark sign in preceding block', 'ZL', atom_len),
    'U08': ('ZL atoms + punctuation', 'ZL', lambda l: atom_len(l) + punct_count(l)),
    'U09': ('ZL atoms, first alternative', 'ZL', atom_len),
    'U10': ('ZL atoms, last alternative', 'ZL', atom_len),
    'U11': ('ZL atoms, unknown counted 0', 'ZL', lambda l: sum(1 for a in vp.atoms(l) if '?' not in a)),
    'U12': ('GC v101 glyph characters', 'GC', gc_count),
    'U13': ('ZL words (split at . and ,)', 'ZL', lambda l: words_count(l, True)),
}
RAW['GC'] = lines_of('GC')

def line_values(unit):
    name, ed, fn = UNIT_FUNCS[unit]
    vals = [fn(l) for l in RAW[ed]]
    if unit == 'U07':
        # add one mark sign to the block that precedes each mark
        vals = vals[:]
        pos = 0
        for k, s in enumerate(SIZES[:-1]):
            pos += s
            vals[pos - 1] += 1
    return vals

def sums(vals, cuts):
    bounds = [0] + list(cuts) + [len(vals)]
    return [sum(vals[bounds[i]:bounds[i + 1]]) for i in range(len(bounds) - 1)]

def stats(block_sums, sizes):
    c = Counter(block_sums)
    top = c.most_common()
    T = top[0][1]
    modal = top[0][0]
    four = [block_sums[i] for i in (0, 4, 5, 7)] if len(block_sums) >= 10 else None
    E = int(four is not None and len(set(four)) == 1 and modal == four[0] and c[four[0]] == 4)
    three = [s for s, n in zip(block_sums, sizes) if n == 3]
    R = (max(three) - min(three)) if len(three) >= 4 else None
    return T, E, R

random.seed(SEED)

# ---- Unit grid at real cuts ----
unit_rows = []
U = {}
for u in UNIT_FUNCS:
    vals = line_values(u)
    bs = sums(vals, CUTS)
    T, E, R = stats(bs, SIZES)
    U[u] = dict(vals=vals, totals=bs, T=T, E=E, R=R)
    unit_rows.append(dict(unit=u, name=UNIT_FUNCS[u][0], edition=UNIT_FUNCS[u][1],
                          totals=' '.join(map(str, bs)), T=T, E=E, R='' if R is None else R))
with (OUT / 'units.csv').open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(unit_rows[0]), lineterminator='\n')
    w.writeheader(); w.writerows(unit_rows)

# ---- Cut grid C4 (all -1/0/+1 shifts) crossed with units ----
shift_rows = []
for u in UNIT_FUNCS:
    vals = U[u]['vals']
    Tdist = Counter(); Edist = 0; tot = 0
    for shifts in itertools.product((-1, 0, 1), repeat=9):
        cuts = [c + s for c, s in zip(CUTS, shifts)]
        if any(b <= a for a, b in zip([0] + cuts, cuts + [len(vals)])):
            continue
        bs = sums(vals, cuts)
        sizes = [b - a for a, b in zip([0] + cuts, cuts + [len(vals)])]
        T, E, R = stats(bs, sizes)
        Tdist[T] += 1; Edist += E; tot += 1
    shift_rows.append(dict(unit=u, n=tot, T1=Tdist[1], T2=Tdist[2], T3=Tdist[3], T4=Tdist[4],
                           frac_T4=round(Tdist[4] / tot, 6), frac_T3plus=round((Tdist[3] + Tdist[4]) / tot, 6),
                           frac_E=round(Edist / tot, 6)))
with (OUT / 'shift-summary.csv').open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(shift_rows[0]), lineterminator='\n')
    w.writeheader(); w.writerows(shift_rows)

# ---- Single-boundary shifts (C3), drop-one-mark (C5), under U01 ----
single_rows = []
base_vals = U['U01']['vals']
for j in range(9):
    for s in (-1, 1):
        cuts = CUTS[:]; cuts[j] += s
        if any(b <= a for a, b in zip([0] + cuts, cuts + [len(base_vals)])):
            single_rows.append(dict(family='C3', variant=f'mark{j+1}{s:+d}', T='', E='', R=''))
            continue
        bs = sums(base_vals, cuts)
        sizes = [b - a for a, b in zip([0] + cuts, cuts + [len(base_vals)])]
        T, E, R = stats(bs, sizes)
        single_rows.append(dict(family='C3', variant=f'mark{j+1}{s:+d}', T=T, E=E, R='' if R is None else R))
for j in range(9):
    cuts = CUTS[:j] + CUTS[j + 1:]
    bs = sums(base_vals, cuts)
    sizes = [b - a for a, b in zip([0] + cuts, cuts + [len(base_vals)])]
    T, E, R = stats(bs, sizes)
    single_rows.append(dict(family='C5', variant=f'drop mark{j+1}', T=T, E='', R=''))
with (OUT / 'cuts.csv').open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['family', 'variant', 'T', 'E', 'R'], lineterminator='\n')
    w.writeheader(); w.writerows(single_rows)

# ---- Nulls C6 (random cuts) and C7 (line permutation) per unit ----
null_rows = []
for u in UNIT_FUNCS:
    vals = U[u]['vals']; n = len(vals)
    c6 = Counter(); c7 = Counter()
    for _ in range(NDRAW):
        cuts = sorted(random.sample(range(1, n), 9))
        sizes = [b - a for a, b in zip([0] + cuts, cuts + [n])]
        c6[stats(sums(vals, cuts), sizes)[0]] += 1
        perm = vals[:]; random.shuffle(perm)
        c7[stats(sums(perm, CUTS), SIZES)[0]] += 1
    null_rows.append(dict(unit=u, T_obs=U[u]['T'],
                          p_random_cut=(c6[4]) / NDRAW,
                          p_permutation=(c7[4]) / NDRAW,
                          perm_T3plus=(c7[3] + c7[4]) / NDRAW))
with (OUT / 'nulls.csv').open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(null_rows[0]), lineterminator='\n')
    w.writeheader(); w.writerows(null_rows)

# ---- C8 manuscript-wide windows ----
recs = [r for r in vp.records('ZL') if r['role'] == 'P0']
Lall = [len(vp.atoms(r['reading'])) for r in recs]
c8 = Counter()
for i in range(len(Lall) - 28):
    c8[stats(sums(Lall[i:i + 29], CUTS), SIZES)[0]] += 1
n8 = sum(c8.values())
man = dict(n_windows=n8, T_dist={str(k): v for k, v in sorted(c8.items())},
           frac_T4=c8[4] / n8, frac_T3plus=(c8[3] + c8[4]) / n8)

# ---- Summary ----
units_T4 = [u for u in UNIT_FUNCS if U[u]['T'] >= 4]
units_E = [u for u in UNIT_FUNCS if U[u]['E'] == 1]
combined = sum(r['frac_T4'] for r in shift_rows) / len(shift_rows)
summary = dict(
    base_totals=U['U01']['totals'], base_T=U['U01']['T'],
    editions_identical=U['U01']['totals'] == U['U02']['totals'],
    n_units=len(UNIT_FUNCS), units_T4=units_T4, units_E=units_E,
    share_units_T4=len(units_T4) / len(UNIT_FUNCS),
    share_units_E=len(units_E) / len(UNIT_FUNCS),
    shift_frac_T4_U01=shift_rows[0]['frac_T4'],
    shift_frac_E_U01=shift_rows[0]['frac_E'],
    combined_unit_shift_frac_T4=combined,
    manuscript_windows=man,
)
(OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
