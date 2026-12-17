"""Q17 optional substitution: space vs competitor identification on ZL/IT.

See PRE-REGISTRATION.md. Family {k,t,p,f}; per character covariate 'clear'
(x > end of the line above); cross-fitted constrained-multinomial pair score.
"""
import collections
import math

import numpy as np

FAMILY = 'ktpf'
K = len(FAMILY)
MARKS = '@+*='

# ---------------------------------------------------------------- parsing

def load_rows(path, name):
    import sys
    sys.path.insert(0, 'src')
    from ivtff import parse_file
    doc = parse_file(path, name)
    rows = []
    for page in doc['page_order']:
        rec = doc['pages'][page]
        hand = rec['header'].get('H')
        for ln in sorted(rec['lines']):
            r = rec['lines'][ln]
            rows.append(dict(page=page, ln=ln, meta=r['meta'], raw=r['raw'],
                             tokens=r['tokens'], hand=hand))
    return rows


def is_paragraph_text(meta):
    m = meta.split(',')[0]
    return len(m) >= 2 and m[0] in MARKS and m[1] == 'P'


def clean_tokens(tokens):
    return [t for t in tokens if t.isascii() and t.isalpha() and t.islower()
            and 1 <= len(t) <= 20]


def width(tokens):
    return sum(len(t) for t in tokens) + max(0, len(tokens) - 1)

# ---------------------------------------------------------------- sites

def build_sites(rows, require_prev2=False):
    """Interior paragraph starts with a paragraph-text line above.

    Each site keeps the family-character list (x position, member index,
    token left edge in the same width metric).
    """
    page_widths = collections.defaultdict(list)
    for r in rows:
        if is_paragraph_text(r['meta']):
            toks = clean_tokens(r['tokens'])
            if toks:
                page_widths[r['page']].append(width(toks))
    W = {p: float(np.percentile(v, 90)) for p, v in page_widths.items()}

    sites = []
    for i, r in enumerate(rows):
        if '<%>' not in r['raw'] or not is_paragraph_text(r['meta']) or i == 0:
            continue
        if rows[i - 1]['page'] != r['page'] or not is_paragraph_text(rows[i - 1]['meta']):
            continue
        prev_toks = clean_tokens(rows[i - 1]['tokens'])
        toks = clean_tokens(r['tokens'])
        if not prev_toks or not toks:
            continue
        prev = width(prev_toks)
        prev2 = None
        if i >= 2 and rows[i - 2]['page'] == r['page'] and is_paragraph_text(rows[i - 2]['meta']):
            p2 = clean_tokens(rows[i - 2]['tokens'])
            if p2:
                prev2 = width(p2)
        if require_prev2 and prev2 is None:
            continue
        xs, ms, tx = [], [], []
        x = 0
        for t in toks:
            start = x
            for ch in t:
                if ch in FAMILY:
                    xs.append(x)
                    ms.append(FAMILY.index(ch))
                    tx.append(start)
                x += 1
            x += 1
        sites.append(dict(page=r['page'], ln=r['ln'], hand=r['hand'], prev=prev,
                          prev2=prev2, W=W[r['page']],
                          s=max(0.0, W[r['page']] - prev),
                          xs=np.array(xs, dtype=float),
                          ms=np.array(ms, dtype=int),
                          tx=np.array(tx, dtype=float)))
    return sites


def bucket_counts(site, prev, level='char'):
    """Family counts per bucket (0 = covered, 1 = clear) for a given prev."""
    pos = site['xs'] if level == 'char' else site['tx']
    clear = pos > prev
    n1 = np.bincount(site['ms'][clear], minlength=K).astype(float)
    n0 = np.bincount(site['ms'][~clear], minlength=K).astype(float)
    return n0, n1


def attach_counts(sites, prev_key='prev', level='char'):
    out = []
    for s in sites:
        prev = s[prev_key]
        if prev is None:
            continue
        n0, n1 = bucket_counts(s, prev, level)
        if n0.sum() + n1.sum() == 0:
            continue
        out.append(dict(s, n0=n0, n1=n1, N0=n0.sum(), N1=n1.sum()))
    return out

# ---------------------------------------------------------------- model

def _newton_pair(N, nA, nB, c, theta, iters=20):
    """1-D Newton for beta in shares ~ theta_j exp(beta c (1_A - 1_B))."""
    ti, tj = theta
    R = max(1e-12, 1.0 - ti - tj)
    b = 0.0
    for _ in range(iters):
        eA = np.exp(np.clip(b * c, -30, 30))
        eB = np.exp(np.clip(-b * c, -30, 30))
        Z = ti * eA + tj * eB + R
        P = (ti * eA - tj * eB) / Z
        g = float(np.sum(c * (nA - nB) - N * c * P))
        h = -float(np.sum(N * c * c * ((ti * eA + tj * eB) / Z - P * P)))
        if h >= -1e-12:
            break
        step = g / h
        b_new = b - step
        if abs(b_new) > 12:
            b_new = math.copysign(12.0, b_new)
        if abs(b_new - b) < 1e-9:
            b = b_new
            break
        b = b_new
    return b


def _gain_pair(N, nA, nB, c, theta, beta):
    ti, tj = theta
    R = max(1e-12, 1.0 - ti - tj)
    z = beta * c
    Z = ti * np.exp(np.clip(z, -30, 30)) + tj * np.exp(np.clip(-z, -30, 30)) + R
    return float(np.sum(z * (nA - nB) - N * np.log(Z)))


def assign_folds(sites, n_folds=5):
    pages = sorted({s['page'] for s in sites})
    fold_of = {p: i % n_folds for i, p in enumerate(pages)}
    return [fold_of[s['page']] for s in sites], fold_of


def score_pairs(sites, folds, n_folds=5):
    """Cross-fitted held-out gain over the null for the 6 unordered pairs.

    Returns dict pair -> dict(dLL, beta) where beta is the clear-mass-weighted
    sum of the per-fold fitted slopes (sign gives the direction).
    """
    pairs = [(i, j) for i in range(K) for j in range(i + 1, K)]
    res = {p: dict(dLL=0.0, beta=0.0) for p in pairs}
    for f in range(n_folds):
        tr = [s for s, fo in zip(sites, folds) if fo != f]
        te = [s for s, fo in zip(sites, folds) if fo == f]
        if not te or not tr:
            continue
        T = np.zeros(K)
        for s in tr:
            T += s['n0'] + s['n1']
        if T.sum() == 0:
            continue
        theta = T / T.sum()
        Ntr = np.array([[s['N0'], s['N1']] for s in tr]).ravel()
        ctr = np.tile([0.0, 1.0], len(tr))
        Mtr = np.array([[s['n0'], s['n1']] for s in tr])
        Nte = np.array([[s['N0'], s['N1']] for s in te]).ravel()
        cte = np.tile([0.0, 1.0], len(te))
        Mte = np.array([[s['n0'], s['n1']] for s in te])
        for (i, j) in pairs:
            beta = _newton_pair(Ntr, Mtr[:, :, i].ravel(), Mtr[:, :, j].ravel(), ctr,
                               (theta[i], theta[j]))
            g = _gain_pair(Nte, Mte[:, :, i].ravel(), Mte[:, :, j].ravel(), cte,
                           (theta[i], theta[j]), beta)
            res[(i, j)]['dLL'] += g
            res[(i, j)]['beta'] += beta * float((cte * Nte).sum())
    return res


def decide(res, margin=4.6):
    pair = max(res, key=lambda p: res[p]['dLL'])
    d = res[pair]['dLL']
    beta = res[pair]['beta']
    if d < margin:
        return dict(decision='abstain', pair=None, gainer=None, loser=None, dLL=d, beta=beta)
    gainer, loser = (pair[0], pair[1]) if beta > 0 else (pair[1], pair[0])
    return dict(decision='choose', pair=pair, gainer=gainer, loser=loser, dLL=d, beta=beta)

# ---------------------------------------------------------------- simulation

def simulate_counts(sites, theta_global, odds=9.0, gain=None, lose=None, rng=None,
                    page_conc=40.0, two=None):
    """Draw family counts for a known witness.

    odds: A:B odds ratio between clear and covered buckets.
    gain/lose: member indices; two: optional list of (gain, lose) pairs applied
    together (descriptive scenario).
    """
    rng = rng or np.random.default_rng(0)
    pages = sorted({s['page'] for s in sites})
    theta_page = {}
    for p in pages:
        a = theta_global * page_conc
        theta_page[p] = rng.dirichlet(a)
    subs = two if two else ([(gain, lose)] if gain is not None else [])
    out = []
    for s in sites:
        th = theta_page[s['page']]
        sh0 = th / th.sum()
        adj = th.copy()
        for (A, B) in subs:
            adj = adj * np.exp(np.array([0.0, 0.0, 0.0, 0.0]) + np.log(odds) * ((np.arange(K) == A).astype(float) - (np.arange(K) == B).astype(float)))
        sh1 = adj / adj.sum()
        n0 = rng.multinomial(int(s['N0']), sh0) if s['N0'] > 0 else np.zeros(K, dtype=int)
        n1 = rng.multinomial(int(s['N1']), sh1) if s['N1'] > 0 else np.zeros(K, dtype=int)
        out.append(dict(s, n0=n0.astype(float), n1=n1.astype(float), N0=float(s['N0']), N1=float(s['N1'])))
    return out
