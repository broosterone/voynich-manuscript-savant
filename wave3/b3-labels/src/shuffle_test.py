#!/usr/bin/env python3
"""Pre-registered shuffle test for B3 label repetition.

Implements exactly the test in ../PRE-REGISTRATION.md:

  R = number of token types occurring on >= 2 distinct pages
  E = sum over types of max(0, pages(type) - 1)
  null: shuffle the pooled token multiset across pages, keeping each
        page's token count; 10,000 permutations, seed 20261216;
        one-sided p = (1 + #{perm >= obs}) / (1 + n).

Sensitivities: S1 multi-character tokens only, S2 tokens without '?',
S3 within-section shuffle, S4 statistic E (reported alongside R).
"""

import collections
import csv
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ivtff import parse_ivtff, label_loci, describe  # noqa: E402

SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
FILES = [('ZL', os.path.join(SHARED, 'ZL3b-n.txt')),
         ('IT', os.path.join(SHARED, 'IT2a-n.txt'))]
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
N_PERM = 10000
SEED = 20261216


def load_pages(path):
    """Return ordered list of (page, section_range, tokens)."""
    pages = parse_ivtff(path)
    meta = {m['page']: m for m in describe(pages)}
    tokens = collections.defaultdict(list)
    for loc in label_loci(pages):
        tokens[loc['page']].extend(loc['tokens'])
    return [(p['page'], meta[p['page']]['section_range'], tokens.get(p['page'], []))
            for p in pages]


def stats(assign):
    pages_of = collections.defaultdict(set)
    for page_idx, toks in enumerate(assign):
        for t in toks:
            pages_of[t].add(page_idx)
    R = sum(1 for s in pages_of.values() if len(s) >= 2)
    E = sum(len(s) - 1 for s in pages_of.values() if len(s) >= 2)
    return R, E


def run(pages, n_perm=N_PERM, seed=SEED, within_section=False):
    sizes = [len(p[2]) for p in pages]
    pool = [t for p in pages for t in p[2]]
    rng = random.Random(seed)
    obs_R, obs_E = stats([p[2] for p in pages])

    if within_section:
        groups = collections.defaultdict(list)
        for i, p in enumerate(pages):
            groups[p[1]].append(i)

    perm_R, perm_E = [], []
    for _ in range(n_perm):
        shuffled = pool[:]
        rng.shuffle(shuffled)
        assign = [[] for _ in pages]
        if within_section:
            # shuffle each section's own token multiset among its pages,
            # keeping page sizes
            for sec, idxs in groups.items():
                sec_pool = [t for i in idxs for t in pages[i][2]]
                rng.shuffle(sec_pool)
                k = 0
                for i in idxs:
                    assign[i] = sec_pool[k:k + sizes[i]]
                    k += sizes[i]
        else:
            pos = 0
            for i, n in enumerate(sizes):
                assign[i] = shuffled[pos:pos + n]
                pos += n
        R, E = stats(assign)
        perm_R.append(R)
        perm_E.append(E)

    def pval(perm, obs):
        return (1 + sum(1 for x in perm if x >= obs)) / (1 + len(perm))

    def pct(perm, q):
        s = sorted(perm)
        return s[int(q * (len(s) - 1))]

    return {
        'R': {'observed': obs_R, 'null_mean': sum(perm_R) / len(perm_R),
              'p2_5': pct(perm_R, 0.025), 'p97_5': pct(perm_R, 0.975),
              'p_value': pval(perm_R, obs_R)},
        'E': {'observed': obs_E, 'null_mean': sum(perm_E) / len(perm_E),
              'p2_5': pct(perm_E, 0.025), 'p97_5': pct(perm_E, 0.975),
              'p_value': pval(perm_E, obs_E)},
        'tokens': len(pool),
        'pages_with_labels': sum(1 for s in sizes if s),
        'permutations': n_perm,
        'seed': seed,
    }


def main():
    results = {}
    top_rows = []
    for tag, path in FILES:
        pages = load_pages(path)
        res = {}
        res['primary'] = run(pages)
        multi = [(p, s, [t for t in toks if len(t) > 1]) for p, s, toks in pages]
        res['S1_multichar'] = run(multi)
        noq = [(p, s, [t for t in toks if '?' not in t]) for p, s, toks in pages]
        res['S2_no_question'] = run(noq)
        res['S3_within_section'] = run(pages, within_section=True)
        results[tag] = res

        pages_of = collections.defaultdict(set)
        occ = collections.Counter()
        for i, (p, s, toks) in enumerate(pages):
            for t in toks:
                pages_of[t].add(p)
                occ[t] += 1
        for t in sorted(pages_of, key=lambda x: (-len(pages_of[x]), -occ[x], x))[:15]:
            secs = sorted({next(sec for pg, sec, _ in pages if pg == p) for p in pages_of[t]})
            top_rows.append({'transcription': tag, 'label': t,
                             'pages': len(pages_of[t]), 'occurrences': occ[t],
                             'sections': '|'.join(secs)})

    with open(os.path.join(DATA, 'shuffle_results.json'), 'w') as fh:
        json.dump(results, fh, indent=2)
        fh.write('\n')

    with open(os.path.join(DATA, 'shuffle_results.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['transcription', 'variant', 'statistic', 'observed',
                    'null_mean', 'p2_5', 'p97_5', 'p_value'])
        for tag, variants in results.items():
            for var, r in variants.items():
                for st in ('R', 'E'):
                    d = r[st]
                    w.writerow([tag, var, st, d['observed'],
                                round(d['null_mean'], 2), d['p2_5'],
                                d['p97_5'], round(d['p_value'], 4)])

    with open(os.path.join(DATA, 'top_repeats.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['transcription', 'label', 'pages',
                                          'occurrences', 'sections'])
        w.writeheader()
        w.writerows(top_rows)

    for tag, variants in results.items():
        print(tag)
        for var, r in variants.items():
            print(f"  {var}: R obs={r['R']['observed']} null={r['R']['null_mean']:.2f} "
                  f"[{r['R']['p2_5']},{r['R']['p97_5']}] p={r['R']['p_value']:.4f} | "
                  f"E obs={r['E']['observed']} null={r['E']['null_mean']:.2f} "
                  f"p={r['E']['p_value']:.4f}")


if __name__ == '__main__':
    main()
