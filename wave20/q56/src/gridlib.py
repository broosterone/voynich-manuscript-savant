"""Q56 shared library: unitization, quire split, Markov models, columnar grids."""
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SEED = 20261217

GROUPS = ("iin", "ch", "sh", "ee", "ii")  # longest match first (fixed in advance)


def group_units(s, mode):
    """U1: single characters. U2: longest match over the fixed grapheme list."""
    if mode == "U1":
        return list(s)
    out = []
    i = 0
    while i < len(s):
        for g in GROUPS:
            if s.startswith(g, i):
                out.append(g)
                i += len(g)
                break
        else:
            out.append(s[i])
            i += 1
    return out


def load_lines():
    recs = defaultdict(list)
    with open(DATA / "lines.jsonl", encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            recs[r["corpus"]].append(r)
    return recs


def split_by_quire(records):
    """Alternate quires (in order of first appearance) into TRAIN and TEST."""
    order = []
    for r in records:
        if r["quire"] not in order:
            order.append(r["quire"])
    assign = {q: ("TRAIN" if i % 2 == 0 else "TEST") for i, q in enumerate(order)}
    train = [r for r in records if assign[r["quire"]] == "TRAIN"]
    test = [r for r in records if assign[r["quire"]] == "TEST"]
    return train, test, assign


def latin_units(path, mode):
    text = Path(path).read_text(encoding="utf-8", errors="ignore").lower()
    letters = "".join(c for c in text if "a" <= c <= "z")
    return group_units(letters, mode)


def wrap_to_lengths(units, lengths):
    """Cut a unit list into lines with the given lengths, cycling lengths if needed."""
    lines = []
    pos = 0
    k = 0
    while pos < len(units):
        L = lengths[k % len(lengths)]
        k += 1
        if L < 2:
            continue
        chunk = units[pos:pos + L]
        if len(chunk) < 2:
            break
        lines.append(chunk)
        pos += L
    return lines


class Markov:
    """Interpolated order-1 / order-2 model with fixed smoothing (pre-registered)."""

    def __init__(self, sequences, order, alpha=10.0):
        self.order = order
        self.alpha = alpha
        self.uni = defaultdict(float)
        self.c1 = defaultdict(lambda: defaultdict(float))
        self.c1v = defaultdict(float)
        self.c2 = defaultdict(lambda: defaultdict(float))
        self.c2v = defaultdict(float)
        n = 0
        for seq in sequences:
            for k, u in enumerate(seq):
                self.uni[u] += 1
                n += 1
                if k >= 1:
                    v = seq[k - 1]
                    self.c1[v][u] += 1
                    self.c1v[v] += 1
                if k >= 2:
                    ctx = (seq[k - 2], seq[k - 1])
                    self.c2[ctx][u] += 1
                    self.c2v[ctx] += 1
        self.N = n
        self.vocab = set(self.uni)

    def p1(self, u):
        return (self.uni.get(u, 0.0) + 0.5) / (self.N + 0.5 * (len(self.vocab) + 1))

    def p(self, u, v, w=None):
        if self.order == 2 and w is not None:
            ctx = (w, v)
            cv = self.c2v.get(ctx, 0.0)
            num = self.c2.get(ctx, {}).get(u, 0.0) + self.alpha * self.p(u, v)
            return num / (cv + self.alpha)
        cv = self.c1v.get(v, 0.0)
        num = self.c1.get(v, {}).get(u, 0.0) + self.alpha * self.p1(u)
        return num / (cv + self.alpha)

    def logp(self, u, v, w=None):
        return math.log2(self.p(u, v, w))


def grid_perm(n, C, inverse=False):
    """Column-major read of a row-major fill; returns the permutation or None."""
    if n <= C:
        return None
    rows = (n + C - 1) // C
    seq = []
    for col in range(C):
        for row in range(rows):
            idx = row * C + col
            if idx < n:
                seq.append(idx)
    if len(seq) != n:
        return None
    if inverse:
        inv = [0] * n
        for k, idx in enumerate(seq):
            inv[idx] = k
        seq = inv
    if all(i == s for i, s in enumerate(seq)):
        return None
    return tuple(seq)


def all_perms(n):
    out = {}
    for C in range(2, 13):
        for inv in (False, True):
            p = grid_perm(n, C, inv)
            if p is not None:
                out[(C, "inv" if inv else "fwd")] = p
    return out


def mar_kod(units, model):
    """Scored transitions of one sequence: mean log2 P over positions k>=1 (M1) or k>=2 (M2)."""
    n = len(units)
    if model.order == 1:
        ks = range(1, n)
    else:
        ks = range(2, n)
    if not ks:
        return 0.0, 0
    tot = 0.0
    for k in ks:
        if model.order == 1:
            tot += model.logp(units[k], units[k - 1])
        else:
            tot += model.logp(units[k], units[k - 1], units[k - 2])
    return tot, len(ks)


def line_deltas(units, model):
    """Per-permutation delta (bits/transition) of a line; returns (dict (C,dir)->delta, ntr)."""
    n = len(units)
    base_sum, ntr = mar_kod(units, model)
    if ntr == 0:
        return {}, 0
    base = base_sum / ntr
    out = {}
    for key, p in all_perms(n).items():
        perm = [units[p[k]] for k in range(n)]
        s, k2 = mar_kod(perm, model)
        if k2 != ntr:
            continue
        out[key] = (s / k2) - base
    return out, ntr


def aggregate(line_stats, n_boot=1999, seed=SEED):
    """Transition-weighted mean delta and its 99% bootstrap CI per permutation key.

    line_stats: list of (delta_dict, ntr). The weight of a line is ntr, its number of
    scored transitions (identical for every permutation of the line)."""
    keys = sorted({k for d, _ in line_stats for k in d})
    res = {}
    if not keys:
        return res
    L = len(line_stats)
    D = np.full((L, len(keys)), np.nan)
    W = np.zeros(L)
    for i, (d, ntr) in enumerate(line_stats):
        W[i] = ntr
        for j, k in enumerate(keys):
            if k in d:
                D[i, j] = d[k]
    rng = np.random.default_rng(seed)
    for j, k in enumerate(keys):
        good = ~np.isnan(D[:, j])
        d = D[good, j]
        w = W[good]
        mean = float((d * w).sum() / w.sum())
        boots = np.empty(n_boot)
        idx_all = rng.integers(0, len(d), size=(n_boot, len(d)))
        for b in range(n_boot):
            ib = idx_all[b]
            boots[b] = (d[ib] * w[ib]).sum() / w[ib].sum()
        lo, hi = np.percentile(boots, [0.5, 99.5])
        res[k] = {"gain": mean, "ci_lo": float(lo), "ci_hi": float(hi), "n_lines": int(good.sum())}
    return res
