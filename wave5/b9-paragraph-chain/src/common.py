"""Common machinery for B9 paragraph chaining.

Pair sets, statistics and permutation nulls exactly as pre-registered in
../PRE-REGISTRATION.md (plus Amendment 1: CHAIN_ADJ uses the exchange null).
"""
import json
import re
import collections
import unicodedata
from pathlib import Path

import numpy as np

SEED = 20261216
GALLOWS = set('ptkf')
ALPHA = 'abcdefghijklmnopqrstuvwxyz'
LET = {c: i for i, c in enumerate(ALPHA)}

PAIR_SET_NAMES = ['ADJ', 'CHAIN', 'CHAIN_ADJ', 'FF', 'LL', 'LINE', 'WI']


def seed_for(name):
    """20261216 + index of the pair set in alphabetical order (pre-registered)."""
    return SEED + PAIR_SET_NAMES.index(name)


def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f]


def load_voynich_pages(path):
    """Ordered page -> paragraphs (sorted by start line), file order = manuscript order."""
    rows = load_jsonl(path)
    pages = collections.OrderedDict()
    for r in rows:
        pages.setdefault(r['page'], []).append(r)
    for p in pages:
        pages[p].sort(key=lambda r: r['start'])
    return pages


class Vocab:
    def __init__(self):
        self.code = {}

    def __call__(self, w):
        if w not in self.code:
            self.code[w] = len(self.code)
        return self.code[w]


def first_letter(w):
    return LET.get(w[0], -1)


def last_letter(w):
    return LET.get(w[-1], -1)


class PairSet:
    """A named collection of blocks; each block yields pairs (u, v).

    kind 'order': block holds the page's paragraphs (first/last word codes of
    each); null = uniform paragraph-order permutation, pairs rebuilt from the
    permuted order as (b[ukey][pi[:-1]], b[vkey][pi[1:]]).
    kind 'exchange': block holds fixed (u, v) pairs; null = permute v within block.
    """

    def __init__(self, name, kind, blocks, ukey=None, vkey='v'):
        self.name = name
        self.kind = kind
        self.blocks = blocks
        self.ukey = ukey
        self.vkey = vkey

    def observed(self):
        us, vs = [], []
        for b in self.blocks:
            if self.kind == 'order':
                us.extend(b[self.ukey][:-1])
                vs.extend(b[self.vkey][1:])
            else:
                us.extend(b['u'])
                vs.extend(b['v'])
        return Sample(us, vs, self.name)

    def null(self, rng):
        us, vs = [], []
        for b in self.blocks:
            if self.kind == 'order':
                k = len(b[self.ukey])
                pi = rng.permutation(k)
                us.extend(b[self.ukey][pi[:-1]])
                vs.extend(b[self.vkey][pi[1:]])
            else:
                m = len(b['u'])
                pi = rng.permutation(m)
                us.extend(b['u'])
                vs.extend(b['v'][pi])
        return Sample(us, vs, self.name)


def make_order_blocks(pages):
    """One block per page with >= 2 paragraphs: first/last word code of each paragraph."""
    blocks = []
    for page, paras in pages.items():
        if len(paras) < 2:
            continue
        blocks.append({
            'page': page,
            'section': paras[0]['section'],
            'lang': paras[0]['lang'],
            'uf': np.array([p['_first_code'] for p in paras], dtype=np.int64),
            'ul': np.array([p['_last_code'] for p in paras], dtype=np.int64),
            'vf': np.array([p['_first_code'] for p in paras], dtype=np.int64),
            'vl': np.array([p['_last_code'] for p in paras], dtype=np.int64),
        })
    return blocks


def make_voynich_pair_sets(pages):
    """All seven pair sets for one transcription, per the pre-registration."""
    ps = {}
    blocks = make_order_blocks(pages)
    ps['CHAIN'] = PairSet('CHAIN', 'order', blocks, ukey='ul', vkey='vf')
    ps['FF'] = PairSet('FF', 'order', blocks, ukey='uf', vkey='vf')
    ps['LL'] = PairSet('LL', 'order', blocks, ukey='ul', vkey='vl')

    # CHAIN_ADJ: exchange null over line-adjacent chain pairs (Amendment 1)
    adj_blocks = []
    for page, paras in pages.items():
        pairs = [(a, b) for a, b in zip(paras, paras[1:]) if b['start'] == a['end'] + 1]
        if pairs:
            adj_blocks.append({
                'page': page,
                'u': np.array([a['_last_code'] for a, b in pairs], dtype=np.int64),
                'v': np.array([b['_first_code'] for a, b in pairs], dtype=np.int64),
            })
    ps['CHAIN_ADJ'] = PairSet('CHAIN_ADJ', 'exchange', adj_blocks)

    # WI: initial vs final of the same paragraph, finals permuted within page
    wi_blocks = []
    for page, paras in pages.items():
        wi_blocks.append({
            'page': page,
            'u': np.array([p['_first_code'] for p in paras], dtype=np.int64),
            'v': np.array([p['_last_code'] for p in paras], dtype=np.int64),
        })
    ps['WI'] = PairSet('WI', 'exchange', wi_blocks)

    # LINE: last word of line l, first word of line l+1, within paragraph
    line_blocks = []
    for page, paras in pages.items():
        us, vs = [], []
        for p in paras:
            for l1, l2 in zip(p['lines'], p['lines'][1:]):
                if l1 and l2:
                    us.append(p['_vocab'](l1[-1]))
                    vs.append(p['_vocab'](l2[0]))
        if us:
            line_blocks.append({'page': page, 'u': np.array(us, dtype=np.int64),
                                'v': np.array(vs, dtype=np.int64)})
    ps['LINE'] = PairSet('LINE', 'exchange', line_blocks)

    # ADJ: every adjacent word pair inside a paragraph
    adjw_blocks = []
    for page, paras in pages.items():
        us, vs = [], []
        for p in paras:
            w = p['words']
            for a, b in zip(w, w[1:]):
                us.append(p['_vocab'](a))
                vs.append(p['_vocab'](b))
        if us:
            adjw_blocks.append({'page': page, 'u': np.array(us, dtype=np.int64),
                                'v': np.array(vs, dtype=np.int64)})
    ps['ADJ'] = PairSet('ADJ', 'exchange', adjw_blocks)
    return ps


class Sample:
    """Arrays of a pair sample: word codes."""

    def __init__(self, u_codes, v_codes, name=''):
        self.u = np.asarray(u_codes, dtype=np.int64)
        self.v = np.asarray(v_codes, dtype=np.int64)
        self.name = name


class LetterLUT:
    """Vectorised word-code -> first/last letter code lookup."""

    def __init__(self, inverse_vocab):
        n = len(inverse_vocab)
        self.first = np.full(n, -1, dtype=np.int64)
        self.last = np.full(n, -1, dtype=np.int64)
        for c, w in inverse_vocab.items():
            self.first[c] = first_letter(w)
            self.last[c] = last_letter(w)


def letter_codes(codes, lut, which):
    return lut.first[codes] if which == 'first' else lut.last[codes]


def entropy(x):
    if len(x) == 0:
        return 0.0
    _, c = np.unique(x, return_counts=True)
    p = c / len(x)
    return float(-(p * np.log2(p)).sum())


def mi(a, b):
    """Plug-in mutual information in bits."""
    n = len(a)
    if n == 0:
        return 0.0
    k = int(b.max()) + 1 if len(b) else 1
    idx = a.astype(np.int64) * k + b
    _, c = np.unique(idx, return_counts=True)
    p = c / n
    hj = float(-(p * np.log2(p)).sum())
    return entropy(a) + entropy(b) - hj


def nmi(a, b):
    m = mi(a, b)
    h = min(entropy(a), entropy(b))
    return m / h if h > 0 else 0.0


def odds_ratio(a_g, b_g):
    n11 = int(np.sum(a_g & b_g))
    n10 = int(np.sum(a_g & ~b_g))
    n01 = int(np.sum(~a_g & b_g))
    n00 = int(np.sum(~a_g & ~b_g))
    return ((n11 + 0.5) * (n00 + 0.5)) / ((n10 + 0.5) * (n01 + 0.5))


def eq_rate(u, v):
    return float(np.mean(u == v)) if len(u) else 0.0


def repeat_pairs(u, v):
    if len(u) == 0:
        return 0
    k = int(v.max()) + 1
    idx = u.astype(np.int64) * k + v
    _, c = np.unique(idx, return_counts=True)
    return int(np.sum(c >= 2))


def dll(u, v, n_folds=10, alpha=4.0):
    """Cross-validated log-loss gain (bits/pair) of a backoff bigram over the marginal."""
    n = len(u)
    if n < n_folds * 2:
        return 0.0
    folds = np.arange(n) % n_folds
    sm, s0, cnt = 0.0, 0.0, 0
    for f in range(n_folds):
        te = folds == f
        tr = ~te
        ut, vt = u[tr], v[tr]
        vu = collections.Counter(vt.tolist())
        pair = collections.Counter(zip(ut.tolist(), vt.tolist()))
        uc = collections.Counter(ut.tolist())
        K = len(vu)
        denom0 = len(vt) + 0.5 * (K + 1)

        def p0(x):
            return (vu.get(x, 0) + 0.5) / denom0

        for i in np.flatnonzero(te):
            a, b = int(u[i]), int(v[i])
            p = (pair.get((a, b), 0) + alpha * p0(b)) / (uc.get(a, 0) + alpha)
            sm += np.log2(p)
            s0 += np.log2(p0(b))
            cnt += 1
    return (sm - s0) / cnt


def stat_values(sample, lut, stats):
    """Compute the requested statistics on one Sample."""
    out = {}
    if not len(sample.u):
        return {s: 0.0 for s in stats}
    uf = lut.first[sample.u]
    ul = lut.last[sample.u]
    vf = lut.first[sample.v]
    if 'M_letter' in stats:
        out['M_letter'] = mi(ul, vf)
    if 'NMI_letter' in stats:
        h = min(entropy(ul), entropy(vf))
        out['NMI_letter'] = mi(ul, vf) / h if h > 0 else 0.0
    if 'M_first' in stats:
        out['M_first'] = mi(uf, vf)
    if 'NMI_first' in stats:
        h = min(entropy(uf), entropy(vf))
        out['NMI_first'] = mi(uf, vf) / h if h > 0 else 0.0
    if 'OR_G' in stats:
        out['OR_G'] = odds_ratio(np.isin(uf, [LET[c] for c in GALLOWS]),
                                np.isin(vf, [LET[c] for c in GALLOWS]))
    if 'M_type' in stats:
        out['M_type'] = mi(sample.u, sample.v)
    if 'NMI_type' in stats:
        h = min(entropy(sample.u), entropy(sample.v))
        out['NMI_type'] = mi(sample.u, sample.v) / h if h > 0 else 0.0
    if 'EQ' in stats:
        out['EQ'] = eq_rate(sample.u, sample.v)
    if 'R2' in stats:
        out['R2'] = repeat_pairs(sample.u, sample.v)
    if 'dLL' in stats:
        out['dLL'] = dll(sample.u, sample.v)
    return out


def summarize(obs, null_vals, two_sided=()):
    res = {}
    for s, o in obs.items():
        arr = np.array(null_vals[s], dtype=float)
        mean = float(arr.mean())
        q95 = float(np.quantile(arr, 0.95))
        q99 = float(np.quantile(arr, 0.99))
        mx = float(arr.max())
        mn = float(arr.min())
        greater = (1 + int(np.sum(arr >= o))) / (1 + len(arr))
        less = (1 + int(np.sum(arr <= o))) / (1 + len(arr))
        if s in two_sided:
            p = min(1.0, 2 * min(greater, less))
        else:
            p = greater
        res[s] = {
            'observed': float(o),
            'null_mean': mean,
            'null_q95': q95,
            'null_q99': q99,
            'null_min': mn,
            'null_max': mx,
            'excess': float(o) - mean,
            'p': p,
            'B': int(len(arr)),
        }
    return res


def run_pair_set(ps, lut, stats, B, two_sided=()):
    rng = np.random.Generator(np.random.PCG64(seed_for(ps.name)))
    obs = stat_values(ps.observed(), lut, stats)
    null = {s: [] for s in stats}
    for _ in range(B):
        vals = stat_values(ps.null(rng), lut, stats)
        for s in stats:
            null[s].append(vals[s])
    return summarize(obs, null, two_sided)
