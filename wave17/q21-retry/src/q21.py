#!/usr/bin/env python3
"""Q21 retry: the eight repeated weights against the Voynich zodiac notices.

Text-only retry of open question Q21 of alxbouchard/voynich-research.
Study 142 (research/2026-12-15-poudres-et-mesures) covered only f103r-f116v.
See ../PRE-REGISTRATION.md for the frozen protocol.
"""
import argparse
import csv
import os
import json
import random
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache

EVA_RE = re.compile(r'^[a-z]+$')
COMMENT_RE = re.compile(r'<!.*?>')


# ---------------------------------------------------------------- parsing
def parse_pages(path):
    pages, cur = [], None
    with open(path, encoding='utf-8') as fh:
        for raw in fh:
            line = raw.rstrip('\n')
            if not line:
                continue
            m = re.match(r'^<([^>]+)>\s?(.*)$', line)
            if not m:
                continue
            tag, rest = m.group(1), m.group(2)
            loc = tag.split(',')[0]
            if '.' not in loc:
                cur = {'id': loc, 'attrs': rest, 'lines': []}
                pages.append(cur)
            elif cur is not None:
                cur['lines'].append((loc, rest))
    return pages


def is_zodiac(page):
    return '$I=Z' in page['attrs']


def line_fields(rest):
    s = rest.replace('<%>', '').replace('<$>', '')
    s = COMMENT_RE.sub('', s)
    raw, buf, sep = [], '', 'START'
    for ch in s:
        if ch in '.,' or ch.isspace():
            if buf:
                raw.append((buf, sep))
                buf = ''
            sep = ch
        else:
            buf += ch
    if buf:
        raw.append((buf, sep))
    out = []
    for i, (val, before) in enumerate(raw):
        after = raw[i + 1][1] if i + 1 < len(raw) else 'END'
        out.append((val, before, after))
    return out


def page_tokens(page):
    toks = []
    for li, (_loc, rest) in enumerate(page['lines']):
        for val, before, after in line_fields(rest):
            plain = bool(EVA_RE.match(val))
            strict = plain and ',' not in (before, after)
            toks.append({'v': val, 'strict': strict, 'plain': plain, 'line': li})
    return toks


def page_stream(tokens):
    return ''.join(t['v'] if t['plain'] else '#' for t in tokens)


# ---------------------------------------------------------------- H1 pairs
def pair_dp(lst, A, B, C):
    caps = {A: 5, B: 2, C: 1}

    @lru_cache(maxsize=None)
    def go(k, a, b, c, blocked):
        if a >= 5 and b >= 2 and c >= 1:
            return True
        if k == len(lst):
            return False
        i, amt = lst[k]
        if go(k + 1, a, b, c, False):
            return True
        if not blocked:
            na, nb, nc = a, b, c
            if amt == A:
                na = min(5, a + 1)
            elif amt == B:
                nb = min(2, b + 1)
            elif amt == C:
                nc = min(1, c + 1)
            nblock = k + 1 < len(lst) and lst[k + 1][0] == i + 1
            if go(k + 1, na, nb, nc, nblock):
                return True
        return False

    return go(0, 0, 0, 0, False)


def pair_hits(tokens):
    occ = defaultdict(list)
    for i in range(1, len(tokens)):
        if tokens[i]['strict'] and tokens[i - 1]['strict']:
            occ[tokens[i]['v']].append((i, tokens[i - 1]['v']))
    hits = []
    for U, lst in occ.items():
        if len(lst) < 8:
            continue
        cnt = Counter(a for _, a in lst)
        A_cands = [a for a, c in cnt.items() if c >= 5]
        B_cands = [a for a, c in cnt.items() if c >= 2]
        C_cands = list(cnt)
        found = None
        for A in A_cands:
            for B in B_cands:
                if B == A:
                    continue
                for C in C_cands:
                    if C in (A, B):
                        continue
                    if pair_dp(lst, A, B, C):
                        found = (A, B, C)
                        break
                if found:
                    break
            if found:
                break
        if found:
            hits.append({'unit': U, 'classes': found, 'occurrences': len(lst)})
    return hits


# ---------------------------------------------------------------- H2 nested
def nested_dp(lst):
    # lst: sorted (start, k) with k in {0,1,2}; quotas 5/1/2, intervals [start, start+4)
    cap = (5, 1, 2)
    f = {(0, 0, 0): -1}
    for p, k in lst:
        new = dict(f)
        for state, end in f.items():
            if p >= end and state[k] < cap[k]:
                ns = list(state)
                ns[k] += 1
                ns = tuple(ns)
                e = p + 4
                if ns not in new or e < new[ns]:
                    new[ns] = e
        f = new
    return (5, 1, 2) in f


def nested_hits(s, max_x=12, stats=None):
    n = len(s)
    Xs = set()
    for p in range(2, n):
        for xl in range(1, min(max_x, p // 2) + 1):
            if s[p - xl:p] == s[p - 2 * xl:p - xl] and '#' not in s[p - 2 * xl:p]:
                Xs.add(s[p - xl:p])
    hits = []
    for X in Xs:
        xl = len(X)
        occ = defaultdict(list)
        for p in range(n - 4 + 1):
            R = s[p:p + 4]
            if '#' in R:
                continue
            k, q = 0, p
            while k < 3 and q - xl >= 0 and s[q - xl:q] == X:
                q -= xl
                k += 1
            if k > 2:
                continue
            occ[R].append((p, k))
        for R, lst in occ.items():
            lst.sort()
            if nested_dp(lst):
                hits.append((X, R))
    if stats is not None:
        stats['x_candidates'] = len(Xs)
        stats['r_pair_occurrences'] = sum(len(v) for v in occ.values())
    return hits


# ---------------------------------------------------------------- controls
SIG_P = ['iij', 'iij', 'j', 'j', 'j', 'ij', 'j', 'j']  # amounts before unit


def signature_tokens():
    toks = []
    for amt in SIG_P:
        toks.append(amt)
        toks.append('lot')
    return toks


def inject(tokens, rng):
    """Insert the 8 (amount, unit) doses as adjacent fields at random slots."""
    slots = sorted(rng.sample(range(len(tokens) + 1), len(SIG_P)))
    res, si = [], 0
    for i in range(len(tokens) + 1):
        if si < len(slots) and slots[si] == i:
            res.append({'v': SIG_P[si], 'strict': True, 'plain': True, 'line': -1})
            res.append({'v': 'lot', 'strict': True, 'plain': True, 'line': -1})
            si += 1
        if i < len(tokens):
            res.append(tokens[i])
    return res


def shuffle_within_lines(tokens, rng):
    byline = defaultdict(list)
    for t in tokens:
        byline[t['line']].append(t)
    out = []
    for li in sorted(byline):
        vals = [t['v'] for t in byline[li]]
        rng.shuffle(vals)
        for t, v in zip(byline[li], vals):
            out.append({'v': v, 'strict': t['strict'], 'plain': t['plain'], 'line': li})
    return out


def decoy(tokens, rng):
    return shuffle_within_lines([dict(t) for t in tokens], rng)


def calibrate_codes(rng, trials=100):
    """Recode the signature with fresh random codes and check inclusion of (X,R)."""
    letters = 'abcdefghijklmnopqrstuvwxyz'
    solid, streamed = 0, 0
    for _ in range(trials):
        unit = ''.join(rng.choice(letters) for _ in range(rng.randint(2, 3)))
        base = ''.join(rng.choice(letters) for _ in range(2))
        amounts = [base * 1, base * 2, base * 3]
        # five of amounts[0], two of amounts[2], one of amounts[1]  -> k classes 0/2/1
        seq = [amounts[0]] * 5 + [amounts[2]] * 2 + [amounts[1]] * 1
        rng.shuffle(seq)
        filler = [''.join(rng.choice(letters) for _ in range(rng.randint(2, 4))) for _ in range(6)]
        parts, toks = [], []
        for i, a in enumerate(seq):
            parts.append(filler[i % len(filler)])
            parts.append(a + unit)
            toks.append(a + unit)
        text = '.'.join(parts)
        R = base + unit
        X = base
        hits = nested_hits(text)
        if (X, R[:4]) in hits:
            solid += 1
        if hits:
            streamed += 1
    return solid, streamed


# ---------------------------------------------------------------- H3
def h3(args):
    weights = {}
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, '..', 'data', 'poids.csv'), encoding='utf-8') as fh:
        for row in csv.DictReader(fh):
            amounts = row['symbolic_amounts'].split()
            weights[row['copy']] = amounts
    out = {'poids': {k: {'amounts': v, 'multiset': dict(Counter(v))} for k, v in weights.items()}}
    forms = ['lot', 'jlot', 'ijlot', 'iijlot']
    for ed in ['ZL3b-n.txt', 'IT2a-n.txt', 'GC2a-n.txt']:
        pages = parse_pages(args.data + '/' + ed)
        whole = Counter()
        suffix = Counter()
        zodiac = Counter()
        maxrep = []
        for p in pages:
            toks = page_tokens(p)
            vals = [t['v'] for t in toks]
            for v in vals:
                if v in forms:
                    whole[v] += 1
                if v.endswith('lot') and v != 'lot':
                    suffix[v] += 1
            if is_zodiac(p):
                c = Counter(v for t in toks if t['strict'] for v in [t['v']])
                if c:
                    g, n = c.most_common(1)[0]
                    maxrep.append((p['id'], g, n))
                for v in vals:
                    if v in forms:
                        zodiac[v] += 1
        out[ed.split('-')[0]] = {'whole_forms': dict(whole), 'lot_final_substrings': dict(suffix),
                                'zodiac_forms': dict(zodiac), 'zodiac_max_group': maxrep}
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- replication
def replicate(args):
    here = os.path.dirname(os.path.abspath(__file__))
    rows = list(csv.DictReader(open(os.path.join(here, '..', 'data', 'paragraphes.csv'), encoding='utf-8')))
    edmap = {'IT': 'IT2a-n.txt', 'ZL': 'ZL3b-n.txt'}
    res = {}
    for ed, fname in edmap.items():
        pages = parse_pages(args.data + '/' + fname)
        order = [loc for p in pages for loc, _ in p['lines']]
        rest = {loc: r for p in pages for loc, r in p['lines']}
        idx = {loc: i for i, loc in enumerate(order)}
        hits = 0
        total = 0
        maxrep = 0
        for row in rows:
            if row['edition'] != ed:
                continue
            if row['start'] not in idx or row['end'] not in idx:
                continue
            total += 1
            toks = []
            for loc in order[idx[row['start']]:idx[row['end']] + 1]:
                for val, before, after in line_fields(rest[loc]):
                    plain = bool(EVA_RE.match(val))
                    strict = plain and ',' not in (before, after)
                    toks.append({'v': val, 'strict': strict, 'plain': plain, 'line': 0})
            if pair_hits(toks):
                hits += 1
            c = Counter(t['v'] for t in toks if t['strict'])
            if c:
                maxrep = max(maxrep, c.most_common(1)[0][1])
        res[ed] = {'paragraphs': total, 'h1_hits': hits, 'max_single_group': maxrep}
    print(json.dumps(res, indent=1))


# ---------------------------------------------------------------- shuffles
def shuffle_control(args):
    rng = random.Random(args.seed)
    rows = []
    for ed in ['ZL3b-n.txt', 'IT2a-n.txt', 'GC2a-n.txt']:
        pages = [p for p in parse_pages(args.data + '/' + ed) if is_zodiac(p)]
        for p in pages:
            toks = page_tokens(p)
            obs1 = 1 if pair_hits(toks) else 0
            obs2 = 1 if nested_hits(page_stream(toks)) else 0
            c1 = c2 = 0
            for _ in range(499):
                st = shuffle_within_lines(toks, rng)
                if pair_hits(st):
                    c1 += 1
                if nested_hits(page_stream(st)):
                    c2 += 1
            rows.append({'edition': ed.split('-')[0], 'page': p['id'], 'h1_obs': obs1,
                         'h1_shuffles': c1, 'h2_obs': obs2, 'h2_shuffles': c2,
                         'p1': round((1 + c1) / 500, 3), 'p2': round((1 + c2) / 500, 3)})
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=['stats', 'run', 'controls', 'h3', 'replicate', 'shuffle'])
    ap.add_argument('--data', default='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
    ap.add_argument('--seed', type=int, default=20261217)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    editions = ['ZL3b-n.txt', 'IT2a-n.txt', 'GC2a-n.txt']
    if args.command == 'stats':
        for ed in editions:
            pages = [p for p in parse_pages(args.data + '/' + ed) if is_zodiac(p)]
            rows = []
            for p in pages:
                toks = page_tokens(p)
                rows.append((p['id'], len(p['lines']), len(toks),
                             sum(1 for t in toks if t['strict']),
                             sum(1 for t in toks if t['plain'])))
            print(ed)
            for r in rows:
                print('  %-6s lines=%-3d fields=%-4d strict=%-4d plain=%-4d' % r)
        return
    if args.command == 'replicate':
        replicate(args)
        return
    if args.command == 'shuffle':
        shuffle_control(args)
        return
    if args.command == 'h3':
        h3(args)
        return
    if args.command == 'run':
        out = []
        for ed in editions:
            pages = [p for p in parse_pages(args.data + '/' + ed) if is_zodiac(p)]
            for p in pages:
                toks = page_tokens(p)
                h1 = pair_hits(toks)
                s = page_stream(toks)
                stats = {}
                h2 = nested_hits(s, stats=stats)
                out.append({'edition': ed.split('-')[0], 'page': p['id'],
                            'fields': len(toks),
                            'strict': sum(1 for t in toks if t['strict']),
                            'chars': len(s),
                            'x_candidates': stats.get('x_candidates', 0),
                            'h1': len(h1), 'h1_units': ';'.join(h['unit'] for h in h1),
                            'h2': len(h2),
                            'h2_pairs': ';'.join(x + '|' + r for x, r in h2[:5])})
        w = csv.DictWriter(sys.stdout, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
        return
    if args.command == 'controls':
        ed = 'ZL3b-n.txt'
        pages = [p for p in parse_pages(args.data + '/' + ed) if is_zodiac(p)]
        page = [p for p in pages if p['id'] == 'f71r'][0]
        toks = page_tokens(page)
        text = ' '.join(t['v'] for t in toks if t['strict'])
        r = {}
        r['page'] = page['id']
        r['tokens'] = len(toks)
        h1 = h2 = 0
        for _ in range(100):
            inj = inject(toks, rng)
            if pair_hits(inj):
                h1 += 1
            if nested_hits(page_stream(inj)):
                h2 += 1
        r['injection_h1'] = h1
        r['injection_h2'] = h2
        d1 = d2 = 0
        for _ in range(100):
            dec = decoy(toks, rng)
            if pair_hits(dec):
                d1 += 1
            if nested_hits(page_stream(dec)):
                d2 += 1
        r['decoy_h1'] = d1
        r['decoy_h2'] = d2
        solid, streamed = calibrate_codes(rng)
        r['recode_group_preserved'] = solid
        r['recode_continuous'] = streamed
        print(json.dumps(r, indent=1))


if __name__ == '__main__':
    main()
