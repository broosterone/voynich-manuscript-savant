"""Run one pre-registered block and checkpoint it to data/blocks/<name>.json."""
import sys, os, json, random, collections
sys.path.insert(0, os.path.dirname(__file__))
from analysis import *

NPERM = 9999
SEED = 20261217
PSEED = 20261218
MARKER = 'qqq'
OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'blocks')
os.makedirs(OUT, exist_ok=True)

def describe(occ):
    bypage = collections.defaultdict(collections.Counter)
    for o in occ:
        bypage[o['page']][o['cat']] += 1
    multi = {p: dict(c) for p, c in bypage.items() if len(c) > 1}
    pairs = collections.Counter()
    for c in multi.values():
        ks = sorted(c)
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                pairs[(ks[i], ks[j])] += 1
    catpages = collections.defaultdict(set)
    for o in occ:
        catpages[o['cat']].add(o['page'])
    return dict(n_labels=len(occ), n_tokens=sum(len(o['tokens']) for o in occ),
                n_pages=len(bypage), n_folios=len({o['folio'] for o in occ}),
                n_multi_pages=len(multi), multi=multi,
                category_pairs={f'{a}|{b}': n for (a, b), n in sorted(pairs.items())},
                pages_per_category={c: len(v) for c, v in sorted(catpages.items())},
                labels_per_category=dict(sorted(collections.Counter(o['cat'] for o in occ).items())),
                distinct_texts=len({' '.join(o['tokens']) for o in occ}))

def run_ABC(occ, groups='page'):
    if os.environ.get('AONLY'):
        return dict(A=run_A(occ, NPERM, SEED, groups))
    A = run_A(occ, NPERM, SEED, groups)
    B = run_stat(occ, stat_B, NPERM, SEED + 1)
    aff = prep_C(occ)
    C = run_stat(occ, lambda o, c: stat_C(o, c, aff), NPERM, SEED + 2)
    return dict(A=A, B=B, C=C, n_labels=len(occ))

def load(name):
    return load_labels('ZL3b-n.txt' if name == 'ZL' else 'IT2a-n.txt')

def block(name):
    if name.startswith('struct_'):
        return describe(load(name[7:]))
    if name.startswith('power_q'):
        q = float(name[7:])
        reps = 200 if q == 0.0 else 100
        occ = load('ZL')
        res = []
        for rep in range(reps):
            rng = random.Random(PSEED + rep)
            idx = [i for i, o in enumerate(occ) if o['cat'] == 'Lf']
            k = int(round(q * len(idx)))
            chosen = set(rng.sample(idx, k)) if k else set()
            po = [dict(o, tokens=o['tokens'] + [MARKER]) if i in chosen else o for i, o in enumerate(occ)]
            seed = PSEED + 1000 + rep
            B = run_stat(po, stat_B, 499, seed)
            aff = prep_C(po)
            C = run_stat(po, lambda o, c: stat_C(o, c, aff), 499, seed + 1)
            res.append(dict(pB=B['p'], pC=C['p']))
        return dict(q=q, reps=reps, res=res)
    if name == 'power_A_q1':
        occ = load('ZL')
        rng = random.Random(PSEED)
        idx = [i for i, o in enumerate(occ) if o['cat'] == 'Lf']
        po = [dict(o, tokens=o['tokens'] + [MARKER]) if i in set(idx) else o for i, o in enumerate(occ)]
        return run_A(po, 499, PSEED + 7)
    tr, kind = name.split('_', 1)
    occ = load(tr)
    if kind == 'primary':
        return run_ABC(occ)
    if kind == 'S1':
        return run_ABC([o for o in occ if len(o['tokens']) == 1])
    if kind == 'S2':
        return run_ABC([o for o in occ if not any('?' in t for t in o['tokens'])])
    if kind == 'S4':
        return run_ABC(occ, groups='folio')
    if kind == 'S5':
        pw = collections.defaultdict(set)
        for o in occ:
            for t in o['tokens']:
                pw[t].add(o['page'])
        keep = {t for t, ps in pw.items() if len(ps) >= 2}
        occ5 = [dict(o, tokens=[t for t in o['tokens'] if t in keep]) for o in occ]
        occ5 = [o for o in occ5 if o['tokens']]
        return dict(B=run_stat(occ5, stat_B, NPERM, SEED + 3), n_labels=len(occ5))
    raise SystemExit('unknown block ' + name)

name = sys.argv[1]
res = block(name)
pth = os.path.join(OUT, name + '.json')
if os.environ.get('AONLY') and os.path.exists(pth):
    old = json.load(open(pth))
    old.update(res)
    res = old
json.dump(res, open(pth, 'w'), indent=1)
print(name, 'done')
