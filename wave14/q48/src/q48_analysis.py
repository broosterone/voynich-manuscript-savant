#!/usr/bin/env python3
"""Q48 - exhaustive analysis of the Codex star-label code ambiguity.

Model M0: code over ASCII EVA characters, widths 1-3, prefix-free,
contains the nine phase-40 codes, <=26 entries, covers every group of the
sample with no remainder, minimal (every entry used).
"""
import csv, json, random, sys, time
from collections import Counter, defaultdict

ROOT = '/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16'
D = ROOT + '/wave14/q48/data/codex/manuscrit'
OUT = ROOT + '/wave14/q48/data/results.json'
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
    """All Ls loci of one edition, markup loci dropped, dotted values split."""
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
    """Left-to-right parse under a prefix-free code; None if no cover."""
    res = []
    i = 0
    while i < len(word):
        for n in range(1, min(WIDTH, len(word) - i) + 1):
            if word[i:i+n] in book:
                res.append(word[i:i+n])
                i += n
                break
        else:
            return None
    return tuple(res)


def enumerate_tables(words, fixed=FIXED, cap=CAP, max_nodes=5_000_000,
                     max_solutions=2_000_000, on_solution=None, seed_order=None):
    """Enumerate all minimal prefix-free tables covering every word.

    Returns dict with counts, node count, caps, and on_solution aggregates.
    """
    words = sorted(set(words), key=lambda w: (len(w), w))
    if seed_order:
        words = seed_order(words)
    nodes = [0]
    nsol = [0]
    capped = [False]
    sol_capped = [False]

    def search(book):
        if capped[0]:
            return
        nodes[0] += 1
        if nodes[0] > max_nodes:
            capped[0] = True
            return
        forbids = {a[:i] for a in book for i in range(1, len(a))}
        for word in words:
            i = 0
            while i < len(word):
                for n in range(1, min(WIDTH, len(word) - i) + 1):
                    if word[i:i+n] in book:
                        i += n
                        break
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
                        seen.add(x)
                        book.add(x)
                        search(book)
                        book.discard(x)
                        if capped[0]:
                            return
                    return
        nsol[0] += 1
        if nsol[0] > max_solutions:
            sol_capped[0] = True
            return
        if on_solution:
            on_solution(frozenset(book))

    search(set(fixed))
    return dict(n=nsol[0], nodes=nodes[0], node_capped=capped[0],
                solution_capped=sol_capped[0])


def reverse_all(strings):
    return [s[::-1] for s in strings]


def aggregate_factory(words, track):
    """Build an on_solution callback collecting pre-registered statistics."""
    stats = dict(
        size_hist=Counter(),
        word_segs={w: set() for w in words},
        word_lengths={w: set() for w in words},
        contains=Counter(),
        seg_counts=Counter(),
    )

    def cb(book):
        stats['size_hist'][len(book)] += 1
        for w in words:
            s = parse(w, book)
            if s is None:
                stats['word_segs'][w].add(None)
                continue
            stats['word_segs'][w].add(s)
            stats['word_lengths'][w].add(len(s))
        for u in track:
            if u in book:
                stats['contains'][u] += 1
        s = parse(track[0], book) if isinstance(track[0], str) else None
        if s is not None:
            stats['seg_counts'][s] += 1
    return cb, stats


def summarize(stats, words):
    return dict(
        size_hist=dict(sorted(stats['size_hist'].items())),
        unique_words=sum(1 for w in words if len(stats['word_segs'][w]) == 1),
        n_words=len(words),
        word_lengths={w: sorted(x for x in stats['word_lengths'][w] if x is not None)
                      for w in words},
        word_nseg={w: len(stats['word_segs'][w]) for w in words},
        contains=dict(stats['contains']),
        seg_counts={ '·'.join(k): v for k, v in stats['seg_counts'].items() },
    )


def fam(words, fixed=FIXED, kind='prefix'):
    """Run one family; kind in prefix, suffix, bifix."""
    t0 = time.time()
    if kind == 'prefix':
        cb, st = aggregate_factory(words, ['octhey', 'ct', 'cth'])
        res = enumerate_tables(words, fixed=fixed, on_solution=cb)
        out = summarize(st, words)
    elif kind == 'suffix':
        rev = reverse_all(words)
        frev = frozenset(x[::-1] for x in fixed)
        cb, st = aggregate_factory(rev, ['yehtco', 'tc', 'htc'])
        res = enumerate_tables(rev, fixed=frev, on_solution=cb)
        out = summarize(st, rev)
        # translate names back
        out['word_lengths'] = {w[::-1]: v for w, v in out['word_lengths'].items()}
        out['word_nseg'] = {w[::-1]: v for w, v in out['word_nseg'].items()}
        out['seg_counts'] = {'·'.join(u[::-1] for u in k.split('·')): v
                             for k, v in out['seg_counts'].items()}
        out['contains'] = {k[::-1]: v for k, v in out['contains'].items()}
    else:
        raise ValueError(kind)
    res.update(out)
    res['seconds'] = round(time.time() - t0, 3)
    return res


def brute_force_check(n_seeds=200, rng_seed=48):
    """C1: compare DFS with brute force on small binary instances."""
    rng = random.Random(rng_seed)
    bad = []
    for seed in range(n_seeds):
        r = random.Random(seed)
        alpha = 'ab'
        words = set()
        while len(words) < 5:
            L = r.randint(1, 6)
            words.add(''.join(r.choice(alpha) for _ in range(L)))
        words = sorted(words)
        cands = sorted({w[i:i+n] for w in words for i in range(len(w))
                        for n in range(1, min(3, len(w)-i)+1)})
        # brute force all prefix-free subsets up to size 7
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
            bad.append(dict(seed=seed, words=words, brute=len(sols), dfs=len(got),
                            missing=sorted(map(sorted, sols-got))[:3],
                            extra=sorted(map(sorted, got-sols))[:3]))
    return dict(seeds=n_seeds, mismatches=len(bad), examples=bad[:3])


def positive_control(n_seeds=100, rng_seed=148):
    """C2: recover a known random table from generated words."""
    ok = 0; fails = []
    for seed in range(n_seeds):
        r = random.Random(1000+seed)
        alpha = 'abcd'
        # random prefix-free table of 6-10 codes
        table = set()
        while len(table) < r.randint(6, 10):
            L = r.randint(1, 3)
            x = ''.join(r.choice(alpha) for _ in range(L))
            if any(x.startswith(a) or a.startswith(x) for a in table):
                continue
            table.add(x)
        words = []
        for _ in range(20):
            k = r.randint(2, 4)
            words.append(''.join(r.choice(sorted(table)) for _ in range(k)))
        held = ''.join(r.choice(sorted(table)) for _ in range(r.randint(2, 4)))
        truth = parse(held, table)
        got_tables = []
        enumerate_tables(words, fixed=frozenset(), cap=26,
                         on_solution=lambda b: got_tables.append(b), max_nodes=200000)
        used = frozenset(u for w in words for u in parse(w, table))
        found = any(used <= b for b in got_tables)
        permitted = set()
        for b in got_tables:
            s = parse(held, b)
            if s is not None:
                permitted.add(s)
        if found and truth in permitted:
            ok += 1
        else:
            fails.append(dict(seed=seed, found=found, truth=truth))
    return dict(seeds=n_seeds, passed=ok, failed=len(fails), examples=fails[:3])


def decoy_control(words, n=200, rng_seed=248, max_nodes=200000):
    """C3: random decoys with the same length multiset."""
    rng = random.Random(rng_seed)
    alphabet = Counter(''.join(words))
    letters = list(alphabet)
    weights = [alphabet[c] for c in letters]
    lengths = [len(w) for w in words]
    feasible = 0; sizes = []; octh_lengths = []; node_capped = 0
    target_idx = words.index('octhey') if 'octhey' in words else 0
    for _ in range(n):
        dec = [''.join(rng.choices(letters, weights, k=L)) for L in lengths]
        st = {'segs': set(), 'size': 0}
        def cb(b, st=st):
            st['size'] += 1
            s = parse(dec[target_idx], b)
            if s is not None:
                st['segs'].add(len(s))
        res = enumerate_tables(dec, fixed=FIXED, cap=CAP, max_nodes=max_nodes,
                               on_solution=cb)
        if res['node_capped'] or res['solution_capped']:
            node_capped += 1
            continue
        if res['n'] > 0:
            feasible += 1
            sizes.append(res['n'])
            octh_lengths.append(sorted(st['segs']))
    return dict(n=n, feasible=feasible, capped=node_capped,
                median_solutions=sorted(sizes)[len(sizes)//2] if sizes else None,
                min_solutions=min(sizes) if sizes else None,
                max_solutions=max(sizes) if sizes else None,
                octhey_analogue_length_sets=Counter(map(tuple, octh_lengths)))


def leave_one_out(words):
    """C4: octhey length set when each group is removed."""
    base = None
    changed = []
    rows = []
    for w in words:
        sub = [x for x in words if x != w]
        lens = set()
        def cb(b, lens=lens):
            s = parse('octhey', b)
            if s is not None:
                lens.add(len(s))
        res = enumerate_tables(sub, fixed=FIXED, cap=CAP, on_solution=cb)
        rows.append(dict(removed=w, lengths=sorted(lens), n=res['n'],
                         capped=res['node_capped'] or res['solution_capped']))
    return rows


def main():
    rows = load_labels()
    words43 = sample_agreement(rows, anchors=False)
    words47 = sample_agreement(rows, anchors=True)
    zl = sample_edition(rows, 'ZL')
    it = sample_edition(rows, 'IT')
    assert len(words43) == 43 and len(words47) == 47
    assert len(zl) == 64 and len(it) == 69, (len(zl), len(it))

    out = dict(meta=dict(
        date='2026-12-16',
        words43=words43, words47=words47,
        n_zl=len(zl), n_it=len(it),
        fixed=sorted(FIXED), width=WIDTH, cap=CAP))

    # primary families
    out['M0_43_prefix'] = fam(words43, kind='prefix')
    out['M0_43_suffix'] = fam(words43, kind='suffix')

    # bifix = prefix solutions that are also suffix-free: compute via
    # intersect of full solution sets on the 43 sample (small family)
    pre = set(); suf = set()
    enumerate_tables(words43, fixed=FIXED, on_solution=lambda b: pre.add(b))
    enumerate_tables(reverse_all(words43), fixed=frozenset(x[::-1] for x in FIXED),
                     on_solution=lambda b: suf.add(frozenset(x[::-1] for x in b)))
    bif = pre & suf
    st = dict(size_hist=Counter(), seg=set(), ct=0, cth=0)
    for b in bif:
        st['size_hist'][len(b)] += 1
        s = parse('octhey', b)
        if s: st['seg'].add(s)
        st['ct'] += 'ct' in b
        st['cth'] += 'cth' in b
    out['M0_43_bifix'] = dict(
        n=len(bif), size_hist=dict(sorted(st['size_hist'].items())),
        octhey_lengths=sorted({len(s) for s in st['seg']}),
        octhey_segs=sorted('·'.join(s) for s in st['seg']),
        ct=st['ct'], cth=st['cth'])

    # anchors included
    out['M0_47_prefix'] = fam(words47, kind='prefix')
    # per edition
    out['M0_ZL64_prefix'] = fam(zl, kind='prefix')
    out['M0_IT69_prefix'] = fam(it, kind='prefix')

    # held-out octhey
    sub = [w for w in words43 if w != 'octhey']
    lens = set(); segs = set()
    def cb(b):
        s = parse('octhey', b)
        if s is not None:
            lens.add(len(s)); segs.add(s)
    res = enumerate_tables(sub, fixed=FIXED, on_solution=cb)
    out['heldout_octhey'] = dict(n_tables=res['n'], lengths=sorted(lens),
                                 segs=sorted('·'.join(s) for s in segs),
                                 capped=res['node_capped'] or res['solution_capped'])

    # no fixed codes
    out['M0_43_nofixed'] = fam(words43, fixed=frozenset(), kind='prefix')

    # assignment counts
    import math
    def perm17(k):
        return math.factorial(17)//math.factorial(17-k) if 0 <= k <= 17 else 0
    hist = out['M0_43_prefix']['size_hist']
    counts = []
    for n, c in hist.items():
        counts.append((n, c, perm17(n-9)))
    vals = sorted(v for n, c, v in counts for _ in range(c))
    out['assignments'] = dict(
        table_I=perm17(19-9), reproduced=(perm17(19-9) == 70572902400),
        min=min(vals), median=vals[len(vals)//2], max=max(vals),
        histogram={str(n): [c, perm17(n-9)] for n, c, v in counts})

    # witnesses
    I = frozenset('a ch ck cp ct d e f h i k l n o p r s t y'.split())
    II = frozenset('a ch ck cp cth d e f h i k l n o p r s t y'.split())
    out['witnesses'] = dict(I_in=any(b == I for b in pre), II_in=any(b == II for b in pre),
                            I_octhey=parse('octhey', I), II_octhey=parse('octhey', II))

    # controls
    out['C1_bruteforce'] = brute_force_check()
    out['C2_positive'] = positive_control()
    out['C3_decoy'] = decoy_control(words43)
    out['C4_leave_one_out'] = leave_one_out(words43)

    json.dump(out, open(OUT, 'w'), indent=1, default=str)
    print(json.dumps({k: (v if k in ('meta',) else
                         {kk: vv for kk, vv in v.items() if kk in
                          ('n','unique_words','n_words','mismatches','passed','failed',
                           'feasible','median_solutions','octhey_lengths','ct','cth',
                           'table_I','reproduced','min','median','max','capped',
                           'node_capped','solution_capped','I_in','II_in')})
                    for k, v in out.items()}, indent=1)[:6000])


if __name__ == '__main__':
    main()
