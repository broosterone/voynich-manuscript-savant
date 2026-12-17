#!/usr/bin/env python3
"""Pre-registered analyses for B2 zodiac (see PRE-REGISTRATION.md)."""
import csv, sys, math, random
from collections import defaultdict, Counter

SEED = 20261216
NPERM = 10000

ORDER = ['f70v2','f70v1','f71r','f71v','f72r1','f72r2','f72r3','f72v3','f72v2','f72v1','f73r','f73v']

def load(path, labels_only=False):
    """Return occ (page -> [tokens]) and loci (page -> [(locus, clock, [tokens])])."""
    occ = defaultdict(list)
    loci = defaultdict(lambda: defaultdict(lambda: {'clock': None, 'tokens': []}))
    with open(path, encoding='utf-8') as fh:
        for row in csv.DictReader(fh):
            page = row['page']; tok = row['token_norm']
            if page not in ORDER:
                continue
            if labels_only and not row['tag'].lstrip('=+*@&').startswith('Lz'):
                continue
            occ[page].append(tok)
            loc = loci[page][row['locus']]
            loc['tokens'].append(tok)
            if row['clock_min'] != '':
                loc['clock'] = int(row['clock_min'])
    return occ, loci

def token_sets(occ):
    return {p: set(occ[p]) for p in ORDER}

def t1(occ, rng, nperm=NPERM):
    pages = [p for p in ORDER if p in occ]
    sizes = {p: len(occ[p]) for p in pages}
    pool = [t for p in pages for t in occ[p]]
    def stat(assign):
        d = Counter()
        for p in pages:
            for t in set(assign[p]):
                d[t] += 1
        return sum(v - 1 for v in d.values() if v >= 2), max(d.values()) if d else 0
    obs_R, obs_M = stat(occ)
    ge = geM = 0
    for _ in range(nperm):
        rng.shuffle(pool)
        assign = {}; i = 0
        for p in pages:
            assign[p] = pool[i:i+sizes[p]]; i += sizes[p]
        R, M = stat(assign)
        ge += R >= obs_R
        geM += M >= obs_M
    return {'R_obs': obs_R, 'p_R': (ge+1)/(nperm+1), 'M_obs': obs_M, 'p_M': (geM+1)/(nperm+1), 'ntok': len(pool)}

def jac(a, b):
    if not a or not b: return 0.0
    return len(a & b) / len(a | b)

def t2(sets, rng, nperm=NPERM):
    pairs = [('f70v1','f71r'), ('f71v','f72r1')]
    obs = sum(jac(sets[a], sets[b]) for a, b in pairs) / 2
    allpairs = [(a,b) for i,a in enumerate(ORDER) for b in ORDER[i+1:]]
    jvals = sorted((jac(sets[a], sets[b]) for a,b in allpairs), reverse=True)
    rank = 1 + sum(1 for v in jvals if v > obs)
    ge = 0
    for _ in range(nperm):
        ps = rng.sample(ORDER, 4)
        s = (jac(sets[ps[0]], sets[ps[1]]) + jac(sets[ps[2]], sets[ps[3]])) / 2
        ge += s >= obs
    return {'J_obs': obs, 'p': (ge+1)/(nperm+1), 'rank_of_mean_pair_J': rank, 'n_pairs': len(allpairs),
            'pair_J': {f'{a}-{b}': round(jac(sets[a],sets[b]), 4) for a,b in pairs}}

def circ_R(minutes):
    if not minutes: return 0.0
    sx = sum(math.cos(2*math.pi*m/1440) for m in minutes)
    sy = sum(math.sin(2*math.pi*m/1440) for m in minutes)
    return math.hypot(sx, sy) / len(minutes)

def t3(loci, rng, nperm=NPERM):
    per = {p: defaultdict(list) for p in ORDER}
    for p in ORDER:
        for loc in loci[p].values():
            if loc['clock'] is None: continue
            for t in loc['tokens']:
                per[p][t].append(loc['clock'])
    diagrams_of = defaultdict(set)
    for p in ORDER:
        for t in per[p]:
            diagrams_of[t].add(p)
    elig = sorted(t for t, ds in diagrams_of.items() if len(ds) >= 3)
    def stat(permap):
        vals = []
        for t in elig:
            ms = [m for p in ORDER for m in permap[p].get(t, [])]
            if len(ms) >= 2:
                vals.append(circ_R(ms))
        return sum(vals)/len(vals) if vals else 0.0
    obs = stat(per)
    ge = 0
    for _ in range(nperm):
        perm = {}
        for p in ORDER:
            locs = list(loci[p].values())
            clocks = [l['clock'] for l in locs if l['clock'] is not None]
            rng.shuffle(clocks)
            d = defaultdict(list)
            k = 0
            for l in locs:
                if l['clock'] is None: continue
                for t in l['tokens']:
                    d[t].append(clocks[k])
                k += 1
            perm[p] = d
        ge += stat(perm) >= obs
    return {'C_obs': obs, 'p': (ge+1)/(nperm+1), 'n_tokens_eligible': len(elig), 'eligible': elig}

if __name__ == '__main__':
    rng = random.Random(SEED)
    for corpus, path in [('ZL', 'data/tokens_zl.csv'), ('IT', 'data/tokens_it.csv')]:
        occ_all, loci = load(path, labels_only=False)
        occ_lab, loci_lab = load(path, labels_only=True)
        sets_all = token_sets(occ_all)
        sets_lab = token_sets(occ_lab)
        print(f'=== {corpus} ===')
        print('pages:', len(occ_all), 'tokens all:', sum(len(v) for v in occ_all.values()),
              'tokens labels:', sum(len(v) for v in occ_lab.values()))
        print('T1 labels:', t1(occ_lab, rng))
        print('T1 all   :', t1(occ_all, rng))
        print('T2 labels:', t2(sets_lab, rng))
        print('T2 all   :', t2(sets_all, rng))
        if corpus == 'ZL':
            print('T3       :', t3(loci_lab, rng))
