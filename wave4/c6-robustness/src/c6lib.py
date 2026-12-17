"""Shared helpers for C6 robustness (Voynich assault, wave 4)."""
import json, os, math, collections
import numpy as np

APP = os.path.join(os.path.dirname(__file__), '..')
DATA = os.path.join(APP, 'data')
PROJ = os.path.abspath(os.path.join(APP, '..', '..'))
SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'

EVA_MULTI = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']
SUFFIX_CLASSES = ['edy', 'dy', 'aiin', 'ey', 'ol', 'ar', 'al', 'or', 'in']

def eva_units(tok):
    out, i = [], 0
    while i < len(tok):
        for m in EVA_MULTI:
            if tok.startswith(m, i):
                out.append(m); i += len(m); break
        else:
            out.append(tok[i]); i += 1
    return out

def suffix_class(tok):
    for s in SUFFIX_CLASSES:
        if tok.endswith(s):
            return s
    return 'other'

def is_prose(meta):
    return len(meta) >= 2 and meta[0] in '@+*=~&' and meta[1] == 'P'

def load_lines():
    return json.load(open(os.path.join(DATA, 'lines_all.json')))

def load_map():
    raw = json.load(open(os.path.join(DATA, 'v101_map_raw.json')))
    return {k: v['eva'] for k, v in raw.items()}

def gc_inventory(lines):
    alpha = set()
    for r in lines['GC']:
        for t in r['tokens']:
            if '?' in t or '@' in t: continue
            alpha.update(t)
    alpha.discard(' ')
    return alpha

def clean(toks, alpha):
    return [t for t in toks if t and '?' not in t and '@' not in t and all(c in alpha for c in t)]

def get_corpora():
    """Return {ZL, IT, GCnative, GCmapped} -> {locus: [tokens]} plus metadata."""
    lines = load_lines()
    eva = set('abcdefghijklmnopqrstuvwxyz')
    gcalpha = gc_inventory(lines)
    mp = load_map()
    out = {}
    out['ZL'] = {r['locus']: clean(r['tokens'], eva) for r in lines['ZL']}
    out['IT'] = {r['locus']: clean(r['tokens'], eva) for r in lines['IT']}
    out['GCnative'] = {r['locus']: clean(r['tokens'], gcalpha) for r in lines['GC']}
    gcm = {}
    for r in lines['GC']:
        toks = clean(r['tokens'], gcalpha)
        gcm[r['locus']] = [''.join(mp.get(c, '') for c in t) for t in toks]
        gcm[r['locus']] = [t for t in gcm[r['locus']] if t]
    out['GCmapped'] = gcm
    meta = {r['locus']: r['meta'] for r in lines['ZL']}
    return out, meta, lines

def cramers_v(table):
    t = np.asarray(table, dtype=float)
    n = t.sum()
    if n == 0: return 0.0, 0.0
    row = t.sum(1, keepdims=True); col = t.sum(0, keepdims=True)
    exp = row @ col / n
    with np.errstate(divide='ignore', invalid='ignore'):
        chi2 = np.nansum((t - exp) ** 2 / exp)
    k = min(t.shape[0] - 1, t.shape[1] - 1)
    return math.sqrt(chi2 / (n * k)), float(chi2)

def mutual_info_bits(table):
    t = np.asarray(table, dtype=float)
    n = t.sum()
    if n == 0: return 0.0
    p = t / n
    pr = p.sum(1, keepdims=True); pc = p.sum(0, keepdims=True)
    with np.errstate(divide='ignore', invalid='ignore'):
        mi = np.nansum(p * np.log2(p / (pr @ pc)))
    return float(max(mi, 0.0))

def entropy_bits(counts):
    c = np.asarray(counts, dtype=float)
    p = c / c.sum()
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())

def nmi_suffix_position(table):
    t = np.asarray(table, dtype=float)
    mi = mutual_info_bits(t)
    h = entropy_bits(t.sum(1))
    return mi / h if h else 0.0, mi, h

def mi_pair(x, y, nx, ny):
    """Plug-in mutual information in bits between two integer sequences."""
    joint = np.bincount(x * ny + y, minlength=nx * ny).reshape(nx, ny).astype(float)
    return mutual_info_bits(joint)

def bh_qvalues(p):
    p = np.asarray(p, dtype=float)
    m = len(p)
    order = np.argsort(p)
    q = np.empty(m)
    prev = 1.0
    for rank in range(m, 0, -1):
        idx = order[rank - 1]
        val = min(prev, p[idx] * m / rank)
        q[idx] = val
        prev = val
    return q
