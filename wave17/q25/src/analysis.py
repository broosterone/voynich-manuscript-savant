"""Q25 vocabulary tests A/B/C with within-page permutation nulls.
Usage: python3 analysis.py [nperm]  (default 9999)"""
import sys, os, json, math, random, collections
sys.path.insert(0, os.path.dirname(__file__))
from ivtff_ext import parse_ivtff, label_loci

SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
FIG = ['Lf', 'Ln', 'Ls', 'Lz', 'Lt', 'Lc']

def folio_of(page):
    return page.split('r')[0].split('v')[0]

def load_labels(fn):
    pages = parse_ivtff(os.path.join(SHARED, fn))
    occ = []
    for loc in label_loci(pages):
        q = 'L' + loc['qual'][0]
        if q in FIG and loc['tokens']:
            occ.append(dict(page=loc['page'], folio=folio_of(loc['page']),
                            cat=q, tokens=loc['tokens']))
    return occ

# ---------------- statistic A ----------------
def prep_A(occ):
    fcs = collections.defaultdict(lambda: collections.defaultdict(set))
    for o in occ:
        for t in o['tokens']:
            fcs[o['folio']][o['cat']].add(t)
    page_cats = collections.defaultdict(set)
    for o in occ:
        page_cats[o['page']].add(o['cat'])
    varying = {o['folio'] for o in occ if len(page_cats[o['page']]) > 1}
    fixed_folios = collections.defaultdict(set)   # (token, cat) -> folios
    for f, cm in fcs.items():
        if f in varying:
            continue
        for c, toks in cm.items():
            for t in toks:
                fixed_folios[(t, c)].add(f)
    fc_index = collections.defaultdict(set)
    for (t, c) in fixed_folios:
        fc_index[t].add(c)
    fixed_sets = []
    for o in occ:
        d = collections.defaultdict(set)
        for t in set(o['tokens']):
            for c in fc_index.get(t, ()):
                d[c] |= fixed_folios[(t, c)]
        fixed_sets.append({c: frozenset(v) for c, v in d.items()})
    return dict(varying=varying, fixed_sets=fixed_sets)

def count_A(occ, cats, prep):
    vf = collections.defaultdict(lambda: collections.defaultdict(set))
    for o, c in zip(occ, cats):
        if o['folio'] in prep['varying']:
            for t in o['tokens']:
                vf[o['folio']][c].add(t)
    # token -> cat -> set of varying folios attesting it
    tokvar = collections.defaultdict(lambda: collections.defaultdict(set))
    for f, cm in vf.items():
        for c, toks in cm.items():
            for t in toks:
                tokvar[t][c].add(f)
    correct = 0
    for i, (o, c) in enumerate(zip(occ, cats)):
        toks = set(o['tokens'])
        fixed = prep['fixed_sets'][i]
        var = collections.defaultdict(set)
        for t in toks:
            for cc, fs in tokvar.get(t, {}).items():
                var[cc] |= fs
        vals = {}
        for cc in set(fixed) | set(var):
            n = len(fixed.get(cc, ())) + len(var.get(cc, set()) - {o['folio']})
            if n:
                vals[cc] = n
        if vals:
            mx = max(vals.values())
            leaders = [cc for cc, v in vals.items() if v == mx]
            if len(leaders) == 1 and leaders[0] == c:
                correct += 1
    return correct

def run_A(occ, nperm, seed, groups='page'):
    prep = prep_A(occ)
    cats = [o['cat'] for o in occ]
    obs = count_A(occ, cats, prep)
    idx = collections.defaultdict(list)
    for i, o in enumerate(occ):
        idx[o[groups]].append(i)
    rng = random.Random(seed)
    work = list(cats)
    hits = 0
    for _ in range(nperm):
        for ids in idx.values():
            vals = [cats[j] for j in ids]
            rng.shuffle(vals)
            for j, v in zip(ids, vals):
                work[j] = v
        if count_A(occ, work, prep) >= obs:
            hits += 1
    return dict(obs=obs, p=(1 + hits) / (1 + nperm), nperm=nperm, hits=hits)

# ---------------- statistic B ----------------
def stat_B(occ, cats):
    n = 0
    joint = {}
    cm = {}
    tm = {}
    for o, c in zip(occ, cats):
        for t in o['tokens']:
            k = (c, t)
            joint[k] = joint.get(k, 0) + 1
            cm[c] = cm.get(c, 0) + 1
            tm[t] = tm.get(t, 0) + 1
            n += 1
    mi = 0.0
    for (c, t), k in joint.items():
        mi += k / n * math.log((k * n) / (cm[c] * tm[t]))
    return mi / math.log(2)

# ---------------- statistic C ----------------
def prep_C(occ):
    aff = []
    members = collections.defaultdict(list)
    for i, o in enumerate(occ):
        t = ''.join(o['tokens'])
        a = set()
        for k in (2, 3, 4):
            if len(t) > k:
                a.add(('p', t[:k])); a.add(('s', t[-k:]))
        aff.append(a)
        for x in a:
            members[x].append(i)
    return aff, dict(members)

def stat_C(occ, cats, prep):
    aff, members = prep
    pages = prep_pages(occ)
    NP = max(pages.values()) + 1
    CI = {c: i for i, c in enumerate(FIG)}
    total = 0
    for ids in members.values():
        byc = {}
        bycp = {}
        for i in ids:
            c = cats[i]
            byc[c] = byc.get(c, 0) + 1
            k = CI[c] * NP + pages[i]
            bycp[k] = bycp.get(k, 0) + 1
        for k in byc.values():
            total += k * (k - 1) // 2
        for k in bycp.values():
            total -= k * (k - 1) // 2
    return total

_PAGE_CACHE = {}
def prep_pages(occ):
    key = id(occ)
    if key not in _PAGE_CACHE:
        m = {}
        for o in occ:
            if o['page'] not in m:
                m[o['page']] = len(m)
        _PAGE_CACHE[key] = {i: m[o['page']] for i, o in enumerate(occ)}
    return _PAGE_CACHE[key]

# ---------------- permutation ----------------
def permute(cats, occ, groups, rng):
    new = list(cats)
    idx = collections.defaultdict(list)
    for i, o in enumerate(occ):
        idx[o[groups]].append(i)
    for g, ids in idx.items():
        vals = [cats[i] for i in ids]
        rng.shuffle(vals)
        for i, v in zip(ids, vals):
            new[i] = v
    return new

def run_stat(occ, statfn, nperm, seed, groups='page', prep=None):
    cats = [o['cat'] for o in occ]
    obs = statfn(occ, cats) if prep is None else statfn(occ, cats, prep)
    rng = random.Random(seed)
    hits = 0
    for _ in range(nperm):
        pc = permute(cats, occ, groups, rng)
        v = statfn(occ, pc) if prep is None else statfn(occ, pc, prep)
        if v >= obs:
            hits += 1
    return dict(obs=obs, p=(1 + hits) / (1 + nperm), nperm=nperm, hits=hits)
