"""H3 GC replication of G1 (position-mediated dependence).

Definitions, thresholds and estimator code are taken from
wave7/g1-position-dependence/src/{g1lib,analyze}.py; only corpus loading and
the clean-token filter are parametrised. See ../PRE-REGISTRATION.md.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from h3lib import (  # noqa: E402
    CLEAN_EVA, gc_inventory, load_map, load_p_lines,
)

POSITIONS = ["first", "second", "middle", "penultimate", "last"]
PIDX = {p: i for i, p in enumerate(POSITIONS)}
N_POS = len(POSITIONS)
SEED = 20261216
B_SHUFFLE = 499
B_SURROGATE = 199
B_CELL = 199
DATA = HERE.parent / "data"


def position_class(i, n):
    """B6 scheme, 0-based index; priority first, second, last, penultimate."""
    if i == 0:
        return "first"
    if i == 1:
        return "second"
    if i == n - 1:
        return "last"
    if i == n - 2:
        return "penultimate"
    return "middle"


def eva_clean(t):
    return t if t is not None and CLEAN_EVA.match(t) else None


def native_clean(alpha):
    def f(t):
        if t is None or not t or "?" in t or "@" in t or len(t) > 20:
            return None
        return t if all(c in alpha for c in t) else None
    return f


def mapped_clean(mp):
    def f(t):
        if t is None or "?" in t or "@" in t:
            return None
        return eva_clean("".join(mp.get(c, "") for c in t))
    return f


class Corpus:
    """One corpus encoded as integer word ids, with reusable line structure."""

    def __init__(self, lines, name, clean_fn):
        self.name = name
        clean = [np.array([clean_fn(t) for t in toks], dtype=object) for toks in lines]
        words = [w for arr in clean for w in arr if w is not None]
        values, counts = np.unique(np.array(words, dtype=object), return_counts=True)
        order = sorted(zip(values.tolist(), counts.tolist()), key=lambda t: (-t[1], t[0]))
        self.vocab = [w for w, _ in order]
        self.word_id = {w: i for i, w in enumerate(self.vocab)}
        self.counts = np.array([c for _, c in order], dtype=np.int64)
        self.n_lines = len(clean)
        self.lengths = np.array([len(a) for a in clean], dtype=np.int64)
        self.offsets = np.concatenate([[0], np.cumsum(self.lengths)])
        self.concat = np.full(int(self.lengths.sum()), -1, dtype=np.int64)
        for li, arr in enumerate(clean):
            off = self.offsets[li]
            for i, w in enumerate(arr):
                if w is not None:
                    self.concat[off + i] = self.word_id[w]
        pair_gi, pair_p, pair_q, line_of_pair = [], [], [], []
        for li, arr in enumerate(clean):
            n = len(arr)
            off = self.offsets[li]
            for i in range(n - 1):
                if arr[i] is not None and arr[i + 1] is not None:
                    pair_gi.append(off + i)
                    pair_p.append(PIDX[position_class(i, n)])
                    pair_q.append(PIDX[position_class(i + 1, n)])
                    line_of_pair.append(li)
        self.pair_gi = np.array(pair_gi, dtype=np.int64)
        self.pair_p = np.array(pair_p, dtype=np.int64)
        self.pair_q = np.array(pair_q, dtype=np.int64)
        self.pair_line = np.array(line_of_pair, dtype=np.int64)
        slot_gi, slot_pos, slot_line = [], [], []
        for li, arr in enumerate(clean):
            n = len(arr)
            off = self.offsets[li]
            for i in range(n):
                if arr[i] is not None:
                    slot_gi.append(off + i)
                    slot_pos.append(PIDX[position_class(i, n)])
                    slot_line.append(li)
        self.slot_gi = np.array(slot_gi, dtype=np.int64)
        self.slot_pos = np.array(slot_pos, dtype=np.int64)
        self.slot_line = np.array(slot_line, dtype=np.int64)
        last_chars = sorted({w[-1] for w in self.vocab})
        first_chars = sorted({w[0] for w in self.vocab})
        last_idx = {c: i for i, c in enumerate(last_chars)}
        first_idx = {c: i for i, c in enumerate(first_chars)}
        self.last_glyph = np.array([last_idx[w[-1]] for w in self.vocab], dtype=np.int64)
        self.first_glyph = np.array([first_idx[w[0]] for w in self.vocab], dtype=np.int64)
        self.n_last = len(last_chars)
        self.n_first = len(first_chars)
        self._pos_dist = {}

    def line_mask(self, min_n):
        return self.lengths >= min_n

    def pair_mask(self, min_n):
        return self.lengths[self.pair_line] >= min_n

    def slot_mask(self, min_n):
        return self.lengths[self.slot_line] >= min_n

    def pairs(self, min_n):
        m = self.pair_mask(min_n)
        return self.pair_gi[m], self.pair_p[m], self.pair_q[m]

    def pool_table(self, min_count):
        table = np.zeros(len(self.vocab), dtype=np.int64)
        keep = np.flatnonzero(self.counts >= min_count)
        for rank, wid in enumerate(keep):
            table[wid] = rank + 1
        return table

    def shuffle(self, rng):
        out = self.concat.copy()
        for li in range(self.n_lines):
            off, n = self.offsets[li], self.lengths[li]
            seg = out[off:off + n]
            idx = np.flatnonzero(seg >= 0)
            vals = seg[idx].copy()
            rng.shuffle(vals)
            seg[idx] = vals
        return out

    def position_distributions(self, min_n):
        if min_n in self._pos_dist:
            return self._pos_dist[min_n]
        m = self.slot_mask(min_n)
        pos = self.slot_pos[m]
        wid = self.concat[self.slot_gi[m]]
        per_pos = []
        for p in range(N_POS):
            sel = wid[pos == p]
            counts = np.bincount(sel, minlength=len(self.vocab)).astype(float)
            probs = counts / counts.sum()
            vals = np.flatnonzero(probs > 0)
            cum = np.cumsum(probs[vals])
            per_pos.append((vals, cum))
        self._pos_dist[min_n] = per_pos
        return per_pos

    def surrogate(self, rng, min_n):
        out = self.concat.copy()
        per_pos = self.position_distributions(min_n)
        m = self.slot_mask(min_n)
        pos = self.slot_pos[m]
        gi = self.slot_gi[m]
        for p in range(N_POS):
            sel = pos == p
            if not sel.any():
                continue
            vals, cum = per_pos[p]
            u = rng.random(int(sel.sum()))
            k = np.clip(np.searchsorted(cum, u, side="right"), 0, len(vals) - 1)
            out[gi[sel]] = vals[k]
        return out


def entropy(ids):
    if len(ids) == 0:
        return 0.0
    _, cnt = np.unique(ids, return_counts=True)
    p = cnt / cnt.sum()
    return float(-(p * np.log2(p)).sum())


def composite(*arrays):
    out = np.zeros(len(arrays[0]), dtype=np.int64)
    for a in arrays:
        a = a.astype(np.int64)
        out = out * (int(a.max()) + 1 if len(a) else 1) + a
    return out


def mi(x, y):
    if len(x) == 0:
        return 0.0
    return entropy(x) + entropy(y) - entropy(composite(x, y))


def cmi(x, y, c):
    if len(x) == 0:
        return 0.0
    hc = entropy(c)
    hxc = entropy(composite(c, x)) - hc
    hyc = entropy(composite(c, y)) - hc
    hxyc = entropy(composite(c, x, y)) - hc
    return hxc + hyc - hxyc


def class_ids(strings):
    cmap = {v: i for i, v in enumerate(sorted(set(strings)))}
    return np.array([cmap[s] for s in strings], dtype=np.int64)


def suffix2(word):
    return word[-2:] if len(word) >= 2 else word


def eva_suffix_class(word):
    for s in ["edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in"]:
        if word.endswith(s):
            return s
    return "other"


def cell_bounds(C):
    order = np.argsort(C, kind="stable")
    cs = C[order]
    ncell = int(cs.max()) + 1
    bounds = np.searchsorted(cs, np.arange(ncell + 1))
    return order, bounds, ncell


def cell_permute(y, rng, cb):
    order, bounds, ncell = cb
    y2 = y.copy()
    for k in range(ncell):
        lo, hi = bounds[k], bounds[k + 1]
        if hi - lo < 2:
            continue
        seg = order[lo:hi]
        vals = y2[seg].copy()
        rng.shuffle(vals)
        y2[seg] = vals
    return y2


def pair_arrays(corpus, big, min_n, pool):
    gi, P, Q = corpus.pairs(min_n)
    X = pool[big[gi]]
    Y = pool[big[gi + 1]]
    C = P * N_POS + Q
    A = corpus.last_glyph[big[gi]]
    B = corpus.first_glyph[big[gi + 1]]
    return X, Y, C, P, Q, A, B


def reverse_mi(corpus, min_n, cid, rng, n_perm=199):
    m = corpus.slot_mask(min_n)
    pos = corpus.slot_pos[m]
    line = corpus.slot_line[m]
    c = cid[m]
    mi_obs = mi(pos, c)
    h = entropy(c)
    order = np.argsort(line, kind="stable")
    ls = line[order]
    bounds = np.searchsorted(ls, np.arange(int(ls.max()) + 2))
    perm = []
    for _ in range(n_perm):
        p = pos.copy()
        for k in range(len(bounds) - 1):
            lo, hi = bounds[k], bounds[k + 1]
            if hi - lo < 2:
                continue
            seg = order[lo:hi]
            vals = p[seg].copy()
            rng.shuffle(vals)
            p[seg] = vals
        perm.append(mi(p, c))
    perm = np.array(perm)
    return {"n": int(m.sum()), "n_classes": int(len(np.unique(c))), "mi": mi_obs,
            "h_class": h, "nmi": (mi_obs / h if h else None),
            "mi_perm_mean": float(perm.mean()), "delta": mi_obs - float(perm.mean()),
            "p": float((1 + (perm >= mi_obs).sum()) / (n_perm + 1))}


def cell_delta_table(corpus, min_n, pool, rng, n_perm=99):
    gi, P, Q = corpus.pairs(min_n)
    X = pool[corpus.concat[gi]]
    Y = pool[corpus.concat[gi + 1]]
    C = P * N_POS + Q
    out = []
    for k in np.unique(C):
        s = C == k
        xs, ys = X[s], Y[s]
        obs = mi(xs, ys)
        pm = np.array([mi(xs, rng.permutation(ys)) for _ in range(n_perm)])
        out.append({"pos_i": POSITIONS[int(k) // N_POS], "pos_j": POSITIONS[int(k) % N_POS],
                    "n": int(s.sum()), "mi": obs, "mi_cell_perm_mean": float(pm.mean()),
                    "delta": obs - float(pm.mean())})
    return out


def run(corpus, min_n, n_shuffle=B_SHUFFLE, n_surrogate=B_SURROGATE, n_cell=B_CELL,
        vocab_min=5, seed=SEED, reverse=False, cells=False, eva=False):
    rng = np.random.default_rng(seed)
    pool = corpus.pool_table(vocab_min)
    X, Y, C, P, Q, A, B = pair_arrays(corpus, corpus.concat, min_n, pool)
    mi_obs, cmi_obs = mi(X, Y), cmi(X, Y, C)
    dep_obs, cmi_dep_obs = mi(A, B), cmi(A, B, C)
    cb = cell_bounds(C)

    mi_sh, dep_sh = [], []
    for _ in range(n_shuffle):
        big = corpus.shuffle(rng)
        Xs, Ys, _, _, _, As, Bs = pair_arrays(corpus, big, min_n, pool)
        mi_sh.append(mi(Xs, Ys))
        dep_sh.append(mi(As, Bs))

    mi_su, cmi_su, dep_su, cmi_dep_su = [], [], [], []
    for _ in range(n_surrogate):
        big = corpus.surrogate(rng, min_n)
        Xs, Ys, Cs, _, _, As, Bs = pair_arrays(corpus, big, min_n, pool)
        mi_su.append(mi(Xs, Ys))
        cmi_su.append(cmi(Xs, Ys, Cs))
        dep_su.append(mi(As, Bs))
        cmi_dep_su.append(cmi(As, Bs, Cs))

    cmi_cp, cmi_dep_cp = [], []
    for _ in range(n_cell):
        cmi_cp.append(cmi(X, cell_permute(Y, rng, cb), C))
        cmi_dep_cp.append(cmi(A, cell_permute(B, rng, cb), C))

    mi_sh, dep_sh = np.array(mi_sh), np.array(dep_sh)
    mi_su, cmi_su = np.array(mi_su), np.array(cmi_su)
    dep_su, cmi_dep_su = np.array(dep_su), np.array(cmi_dep_su)
    cmi_cp, cmi_dep_cp = np.array(cmi_cp), np.array(cmi_dep_cp)

    w = {"mi_obs": mi_obs, "mi_shuf_mean": float(mi_sh.mean()),
         "delta_mi": mi_obs - float(mi_sh.mean()),
         "mi_surr_mean": float(mi_su.mean()),
         "mi_pos_surr": float(mi_su.mean() - mi_sh.mean()),
         "cmi_obs": cmi_obs, "cmi_surr_mean": float(cmi_su.mean()),
         "delta_cmi_surr": cmi_obs - float(cmi_su.mean()),
         "p_pos_surr": float((1 + (cmi_su >= cmi_obs).sum()) / (n_surrogate + 1)),
         "cmi_cell_mean": float(cmi_cp.mean()),
         "delta_cmi_cell": cmi_obs - float(cmi_cp.mean()),
         "p_cell": float((1 + (cmi_cp >= cmi_obs).sum()) / (n_cell + 1)),
         "cell_p99": float(np.percentile(cmi_cp, 99)),
         "cmi_given_p": cmi(X, Y, P), "cmi_given_q": cmi(X, Y, Q)}
    w["share_surr"] = (w["delta_cmi_surr"] / w["delta_mi"]) if w["delta_mi"] > 0.01 else None
    w["share_cell"] = (w["delta_cmi_cell"] / w["delta_mi"]) if w["delta_mi"] > 0.01 else None

    g = {"dep_obs": dep_obs, "dep_shuf_mean": float(dep_sh.mean()),
         "delta_dep": dep_obs - float(dep_sh.mean()),
         "dep_surr_mean": float(dep_su.mean()),
         "cmi_obs": cmi_dep_obs, "cmi_surr_mean": float(cmi_dep_su.mean()),
         "delta_cmi_surr": cmi_dep_obs - float(cmi_dep_su.mean()),
         "p_pos_surr": float((1 + (cmi_dep_su >= cmi_dep_obs).sum()) / (n_surrogate + 1)),
         "cmi_cell_mean": float(cmi_dep_cp.mean()),
         "delta_cmi_cell": cmi_dep_obs - float(cmi_dep_cp.mean()),
         "p_cell": float((1 + (cmi_dep_cp >= cmi_dep_obs).sum()) / (n_cell + 1)),
         "cell_p99": float(np.percentile(cmi_dep_cp, 99))}
    g["share_surr"] = (g["delta_cmi_surr"] / g["delta_dep"]) if g["delta_dep"] > 0.01 else None
    g["share_cell"] = (g["delta_cmi_cell"] / g["delta_dep"]) if g["delta_dep"] > 0.01 else None

    res = {"min_n": min_n, "vocab_min": vocab_min, "n_pairs": int(len(X)),
           "vocab_size": int(len(np.unique(pool)) - (1 if (pool == 0).any() else 0)),
           "n_shuffle": n_shuffle, "n_surrogate": n_surrogate, "n_cell": n_cell,
           "word": w, "glyph": g}
    if reverse:
        words = corpus.concat[corpus.slot_gi]
        res["reverse"] = {
            "suffix2": reverse_mi(corpus, min_n,
                                  class_ids([suffix2(corpus.vocab[i]) for i in words]),
                                  np.random.default_rng(seed + 1)),
            "word": reverse_mi(corpus, min_n, pool[words], np.random.default_rng(seed + 2))}
        if eva:
            res["reverse"]["eva_suffix"] = reverse_mi(
                corpus, min_n,
                class_ids([eva_suffix_class(corpus.vocab[i]) for i in words]),
                np.random.default_rng(seed + 3))
    if cells:
        res["cells"] = cell_delta_table(corpus, min_n, pool, rng, n_perm=99)
    return res


def main():
    t0 = time.time()
    mp = load_map(DATA / "v101_map_raw.json")
    zl_lines = load_p_lines(DATA / "ZL3b-n.txt", lowercase=True)
    gc_raw = load_p_lines(DATA / "GC2a-n.txt", lowercase=False)
    alpha = gc_inventory(gc_raw)

    corpora = {
        "ZL": Corpus(zl_lines, "ZL", eva_clean),
        "GCm": Corpus(gc_raw, "GCm", mapped_clean(mp)),
        "GCn": Corpus(gc_raw, "GCn", native_clean(alpha)),
    }
    out = {}
    for name, c in corpora.items():
        print(name, "lines", c.n_lines, "types", len(c.vocab), flush=True)
        out[name + "/n5"] = run(c, 5, reverse=True, cells=True, eva=(name != "GCn"))
        print(name + "/n5", round(time.time() - t0, 1), "s", flush=True)
    with open(DATA / "g1_results.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("written", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
