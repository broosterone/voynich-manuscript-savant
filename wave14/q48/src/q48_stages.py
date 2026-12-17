#!/usr/bin/env python3
"""Q48 - staged exhaustive analysis of the Codex star-label code ambiguity.

Model M0: code over ASCII EVA characters, widths 1-3, prefix-free,
contains the nine phase-40 codes, <=26 entries, covers every group of the
sample with no remainder, minimal (every entry used).
Stages: fams, c1c2, c3, c4. Each stage writes data/results_<stage>.json.
"""
import csv, json, math, random, sys, time
from collections import Counter

ROOT = '/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16'
D = ROOT + '/wave14/q48/data/codex/manuscrit'
OUTDIR = ROOT + '/wave14/q48/data'
WIDTH = 3
CAP = 26
FIXED = frozenset(['a','t','y','l','o','ch','r','d','p'])


def load_labels():
    return list(csv.DictReader(open(D + '/labels.csv')))


def sample_agreement(rows, anchors=False):
    kept = [r for r in rows if r['source'] == 'both' and r['reason'] == 'kept'
            and (anchors or r['anchor'] != '1')]
    groups = []
    for r in kept:
        groups += r['ZL'].split('.')
    return groups


def sample_edition(rows, src):
    out = []
    for r in rows:
        if r['source'] != src:
            continue
        v = r[src]
        if any(c in v for c in '@{},[]'):
            continue
        out += v.split('.')
    return out


def parse(word, book):
    res = []
    i = 0
    while i < len(word):
        for n in range(1, min(WIDTH, len(word) - i) + 1):
            if word[i:i+n] in book:
                res.append(word[i:i+n]); i += n
                break
        else:
            return None
    return tuple(res)


def enumerate_tables(words, fixed=FIXED, cap=CAP, max_nodes=5_000_000,
                     max_solutions=2_000_000, on_solution=None):
    words = sorted(set(words), key=lambda w: (len(w), w))
    nodes = [0]; nsol = [0]; capped = [False]; sol_capped = [False]

    def search(book):
        if capped[0]:
            return
        nodes[0] += 1
        if nodes[0] > max_nodes:
            capped[0] = True; return
        forbids = {a[:i] for a in book for i in range(1, len(a))}
        for word in words:
            i = 0
            while i < len(word):
                for n in range(1, min(WIDTH, len(word) - i) + 1):
                    if word[i:i+n] in book:
                        i += n; break
                else:
                    seen = set()
                    for n in range(1, min(WIDTH, len(word) - i) + 1):
                        x = word[i:i+n]
                        if x in seen or x in forbids:
                            continue
                        if any(x.startswith(a) or a.startswith(x) for a in book):
                            continue
                        if len(book) >= cap:
                            continue
                        seen.add(x); book.add(x); search(book); book.discard(x)
                        if capped[0]:
                            return
                    return
        nsol[0] += 1
        if nsol[0] > max_solutions:
            sol_capped[0] = True; return
        if on_solution:
            on_solution(frozenset(book))

    search(set(fixed))
    return dict(n=nsol[0], nodes=nodes[0], node_capped=capped[0],
                solution_capped=sol_capped[0])


def run_family(words, name, fixed=FIXED, light=False, max_nodes=5_000_000,
               max_solutions=2_000_000):
    t0 = time.time()
    size_hist = Counter()
    seg_octhey = Counter()
    lengths = set()
    contains = Counter()
    word_segs = {w: set() for w in ([] if light else words)}

    def cb(book):
        size_hist[len(book)] += 1
        s = parse('octhey', book)
        if s is not None:
            seg_octhey[s] += 1
            lengths.add(len(s))
        for u in ('ct', 'cth'):
            if u in book:
                contains[u] += 1
        if not light:
            for w in words:
                ps = parse(w, book)
                if ps is not None:
                    word_segs[w].add(ps)

    res = enumerate_tables(words, fixed=fixed, on_solution=cb,
                           max_nodes=max_nodes, max_solutions=max_solutions)
    out = dict(name=name, n=res['n'], nodes=res['nodes'],
               node_capped=res['node_capped'],
               solution_capped=res['solution_capped'],
               size_hist=dict(sorted(size_hist.items())),
               octhey_lengths=sorted(lengths),
               octhey_segs={'·'.join(k): v for k, v in sorted(seg_octhey.items())},
               contains=dict(contains),
               seconds=round(time.time() - t0, 1))
    if not light:
        out['unique_words'] = sum(1 for w in words if len(word_segs[w]) == 1)
        out['n_words'] = len(words)
        out['word_length_sets'] = {w: sorted({len(s) for s in word_segs[w]})
                                   for w in words}
        out['word_nseq'] = {w: len(word_segs[w]) for w in words}
    print(name, {k: out[k] for k in ('n', 'nodes', 'node_capped',
                                    'solution_capped', 'octhey_lengths',
                                    'seconds')}, flush=True)
    return out


def stage_fams():
    rows = load_labels()
    w43 = sample_agreement(rows, anchors=False)
    w47 = sample_agreement(rows, anchors=True)
    zl = sample_edition(rows, 'ZL')
    it = sample_edition(rows, 'IT')
    assert len(w43) == 43 and len(w47) == 47 and len(zl) == 64 and len(it) == 69
    out = dict(meta=dict(words43=w43, n_zl=len(zl), n_it=len(it)))
    out['M0_43_prefix'] = run_family(w43, 'M0_43_prefix')
    out['M0_43_suffix'] = run_family([w[::-1] for w in w43], 'M0_43_suffix_rev',
                                    fixed=frozenset(x[::-1] for x in FIXED))
    # bifix: prefix tables on the sample that are also suffix-free
    pre = set(); suf = set()
    enumerate_tables(w43, fixed=FIXED, on_solution=lambda b: pre.add(b))
    enumerate_tables([w[::-1] for w in w43],
                     fixed=frozenset(x[::-1] for x in FIXED),
                     on_solution=lambda b: suf.add(frozenset(x[::-1] for x in b)))
    bif = pre & suf
    segs = Counter(); ct = cth = 0
    for b in bif:
        s = parse('octhey', b)
        if s: segs[s] += 1
        ct += 'ct' in b; cth += 'cth' in b
    out['M0_43_bifix'] = dict(n=len(bif), ct=ct, cth=cth,
                             octhey_lengths=sorted({len(s) for s in segs}),
                             octhey_segs={'·'.join(k): v for k, v in segs.items()},
                             size_hist=dict(sorted(Counter(len(b) for b in bif).items())))
    print('M0_43_bifix', {k: out['M0_43_bifix'][k] for k in ('n', 'ct', 'cth', 'octhey_lengths')}, flush=True)
    out['M0_47_prefix'] = run_family(w47, 'M0_47_prefix')
    out['M0_ZL64_prefix'] = run_family(zl, 'M0_ZL64_prefix', light=True)
    out['M0_IT69_prefix'] = run_family(it, 'M0_IT69_prefix', light=True)
    # held-out octhey
    sub = [w for w in w43 if w != 'octhey']
    lens = set(); segs = set()
    def cb(b):
        s = parse('octhey', b)
        if s is not None:
            lens.add(len(s)); segs.add(s)
    res = enumerate_tables(sub, fixed=FIXED, on_solution=cb)
    out['heldout_octhey'] = dict(n_tables=res['n'], lengths=sorted(lens),
                                 segs=sorted('·'.join(s) for s in segs),
                                 capped=res['node_capped'] or res['solution_capped'])
    print('heldout_octhey', out['heldout_octhey'], flush=True)
    out['M0_43_nofixed'] = run_family(w43, 'M0_43_nofixed', fixed=frozenset())
    # assignment counts
    def perm17(k):
        return math.factorial(17) // math.factorial(17-k) if 0 <= k <= 17 else 0
    hist = out['M0_43_prefix']['size_hist']
    vals = sorted(perm17(n-9) for n, c in hist.items() for _ in range(c))
    out['assignments'] = dict(table_I=perm17(10),
                             reproduced=(perm17(10) == 70572902400),
                             min=min(vals), median=vals[len(vals)//2],
                             max=max(vals),
                             by_size={str(n): [c, perm17(n-9)] for n, c in hist.items()})
    I = frozenset('a ch ck cp ct d e f h i k l n o p r s t y'.split())
    II = frozenset('a ch ck cp cth d e f h i k l n o p r s t y'.split())
    out['witnesses'] = dict(I_in=I in pre, II_in=II in pre,
                            I_octhey=parse('octhey', I), II_octhey=parse('octhey', II))
    json.dump(out, open(OUTDIR + '/results_fams.json', 'w'), indent=1, default=str)
    print('WROTE results_fams.json', flush=True)


def brute_force_check(n_seeds=200):
    bad = []
    for seed in range(n_seeds):
        r = random.Random(seed)
        alpha = 'ab'
        words = set()
        while len(words) < 5:
            words.add(''.join(r.choice(alpha) for _ in range(r.randint(1, 4))))
        words = sorted(words)
        cands = sorted({w[i:i+n] for w in words for i in range(len(w))
                        for n in range(1, min(3, len(w)-i)+1)})
        sols = set()
        def rec(idx, book):
            if idx == len(cands):
                if all(parse(w, book) is not None for w in words):
                    if all(any(u in parse(w, book) for w in words) for u in book):
                        sols.add(frozenset(book))
                return
            x = cands[idx]
            rec(idx+1, book)
            if len(book) < 7 and not any(x.startswith(a) or a.startswith(x) for a in book):
                book.add(x); rec(idx+1, book); book.discard(x)
        rec(0, set())
        got = set()
        enumerate_tables(words, fixed=frozenset(), cap=7,
                         on_solution=lambda b: got.add(b))
        if got != sols:
            bad.append(dict(seed=seed, words=words, brute=len(sols), dfs=len(got)))
    return dict(seeds=n_seeds, mismatches=len(bad), examples=bad[:5])


def positive_control(n_seeds=100):
    ok = 0; fails = []
    for seed in range(n_seeds):
        r = random.Random(1000+seed)
        alpha = 'abcd'
        table = set()
        while len(table) < r.randint(6, 10):
            x = ''.join(r.choice(alpha) for _ in range(r.randint(1, 3)))
            if any(x.startswith(a) or a.startswith(x) for a in table):
                continue
            table.add(x)
        words = [''.join(r.choice(sorted(table)) for _ in range(r.randint(2, 4)))
                 for _ in range(20)]
        held = ''.join(r.choice(sorted(table)) for _ in range(r.randint(2, 4)))
        truth = parse(held, table)
        tables = []
        enumerate_tables(words, fixed=frozenset(), cap=26,
                         on_solution=lambda b: tables.append(b), max_nodes=200000)
        used = frozenset(u for w in words for u in parse(w, table))
        found = any(used <= b for b in tables)
        permitted = {s for b in tables if (s := parse(held, b)) is not None}
        if found and truth in permitted:
            ok += 1
        else:
            fails.append(dict(seed=seed, found=found, truth=truth))
    return dict(seeds=n_seeds, passed=ok, failed=len(fails), examples=fails[:3])


def stage_c1c2():
    out = dict(C1_bruteforce=brute_force_check(), C2_positive=positive_control())
    json.dump(out, open(OUTDIR + '/results_c1c2.json', 'w'), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str), flush=True)


def stage_c3(n=200, max_nodes=200000):
    rows = load_labels()
    words = sample_agreement(rows, anchors=False)
    rng = random.Random(248)
    alphabet = Counter(''.join(words))
    letters = list(alphabet); weights = [alphabet[c] for c in letters]
    lengths = [len(w) for w in words]
    target = words.index('octhey')
    feasible = capped = 0
    sizes = []; lensets = Counter()
    for k in range(n):
        dec = [''.join(rng.choices(letters, weights, k=L)) for L in lengths]
        segs = set()
        def cb(b, segs=segs, dec=dec):
            s = parse(dec[target], b)
            if s is not None:
                segs.add(len(s))
        res = enumerate_tables(dec, fixed=FIXED, max_nodes=max_nodes, on_solution=cb)
        if res['node_capped'] or res['solution_capped']:
            capped += 1; continue
        if res['n']:
            feasible += 1; sizes.append(res['n']); lensets[tuple(sorted(segs))] += 1
    out = dict(n=n, feasible=feasible, capped=capped,
               min_solutions=min(sizes) if sizes else None,
               median_solutions=sorted(sizes)[len(sizes)//2] if sizes else None,
               max_solutions=max(sizes) if sizes else None,
               octhey_analogue_length_sets={str(k): v for k, v in lensets.items()})
    json.dump(out, open(OUTDIR + '/results_c3.json', 'w'), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str), flush=True)


def stage_c4():
    rows = load_labels()
    words = sample_agreement(rows, anchors=False)
    rowsout = []
    for w in words:
        sub = [x for x in words if x != w]
        lens = set()
        def cb(b, lens=lens):
            s = parse('octhey', b)
            if s is not None:
                lens.add(len(s))
        res = enumerate_tables(sub, fixed=FIXED, on_solution=cb)
        rowsout.append(dict(removed=w, lengths=sorted(lens), n=res['n'],
                            capped=res['node_capped'] or res['solution_capped']))
        print(w, rowsout[-1], flush=True)
    json.dump(rowsout, open(OUTDIR + '/results_c4.json', 'w'), indent=1, default=str)
    print('WROTE results_c4.json', flush=True)


if __name__ == '__main__':
    stage = sys.argv[1] if len(sys.argv) > 1 else 'fams'
    {'fams': stage_fams, 'c1c2': stage_c1c2, 'c3': stage_c3, 'c4': stage_c4}[stage]()
