"""Q26: reconstruct the GenB row law from published files. No network."""
import json
import itertools
from collections import Counter, defaultdict
from math import log2
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent   # wave17/q26
DATA = HOME / 'data'
SHARED = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')


def load_rows():
    raw = json.loads((DATA / 'row_clusters.json').read_text())
    rows, pages = Counter(), {}
    for sig, info in raw.items():
        key = tuple(sig.split('|'))
        assert len(key) == 4, (sig, key)
        rows[key] = info['total_tokens']
        pages[key] = info['pages']
    return rows, pages


def load_sub4():
    vals = json.loads((DATA / 'upstream/slot4_decomposition.json').read_text())
    def conv(d):
        return {k.replace('(empty)', ''): n for k, n in d.items()}
    return [conv(vals['sub4' + s]) for s in 'abc']


def build_law():
    """J[form][row] = summed path weight, as in study 136's table136.py."""
    rows, pages = load_rows()
    subs = load_sub4()
    J = defaultdict(Counter)
    for (row, n), (x, i), (y, j), (z, k) in itertools.product(
            rows.items(), subs[0].items(), subs[1].items(), subs[2].items()):
        a, b, c, d = row
        w = a + b + c + x + y + z + d or 'd'
        J[w][row] += n * i * j * k
    return J, rows, pages, subs


def posteriors(J):
    """q[form] = {row: posterior}; total weight."""
    total = sum(sum(c.values()) for c in J.values())
    q = {}
    for w, c in J.items():
        s = sum(c.values())
        q[w] = {r: v / s for r, v in c.items()}
    return q, total


def row_marginal(J, total):
    p = Counter()
    for w, c in J.items():
        for r, v in c.items():
            p[r] += v
    return {r: v / total for r, v in p.items()}


def summarize(J, total):
    p = row_marginal(J, total)
    out = {}
    out['rows'] = len(p)
    out['forms'] = len(J)
    out['weight_total'] = total
    out['by_preimages'] = dict(Counter(len(c) for c in J.values()))
    out['unique_mass'] = sum(sum(c.values()) for c in J.values() if len(c) == 1) / total
    out['best_rate'] = sum(max(c.values()) for c in J.values()) / total
    H = -sum(v * log2(v) for v in p.values())
    Hcond = 0.0
    for w, c in J.items():
        s = sum(c.values())
        for v in c.values():
            q = v / s
            Hcond -= (s / total) * q * log2(q)
    out['entropy_rows'] = H
    out['entropy_given_form'] = Hcond
    out['mutual_info'] = H - Hcond
    out['prior_rate'] = sum(v * v for v in p.values())
    return out, p


def it_pages():
    import sys
    sys.path.insert(0, str(DATA / 'upstream'))
    from parse_ivtff import parse_ivtff
    pages = defaultdict(list)
    for locus, w in parse_ivtff(str(SHARED / 'IT2a-n.txt')):
        pages[locus.split('.')[0]].append(w)
    return pages
