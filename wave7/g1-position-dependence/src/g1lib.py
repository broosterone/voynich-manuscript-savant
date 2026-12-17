"""G1 position-mediated dependence - shared code.

Corpora loading, integer encoding, position classes, entropy/MI/CMI estimators,
shuffle and position-only surrogate nulls.

All plug-in information quantities are exact from count tables:
MI(X;Y) = H(X) + H(Y) - H(X,Y)
CMI(X;Y|C) = H(X|C) + H(Y|C) - H(X,Y|C),  H(.|C) = H(.,C) - H(C).
"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file  # noqa: E402

CLEAN_RE = re.compile(r"^[a-z]{1,20}$")
POSITIONS = ["first", "second", "middle", "penultimate", "last"]
PIDX = {p: i for i, p in enumerate(POSITIONS)}
N_POS = len(POSITIONS)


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


def is_prose(meta):
    return len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"


def load_lines(path, name):
    path = Path(path)
    if name in ("ZL", "IT"):
        parsed = parse_file(str(path), name)
        lines = []
        for page in parsed["page_order"]:
            for lineno in sorted(parsed["pages"][page]["lines"]):
                rec = parsed["pages"][page]["lines"][lineno]
                if not is_prose(rec["meta"]):
                    continue
                lines.append([t.lower() for t in rec["tokens"]])
        return lines
    with open(path, "r", encoding="utf-8") as fh:
        return [[t.lower() for t in raw.split()] for raw in fh]


def clean_lines(lines):
    return [np.array([t if CLEAN_RE.match(t) else None for t in toks], dtype=object)
            for toks in lines]


class Corpus:
    """One corpus encoded as integer word ids, with reusable line structure."""

    def __init__(self, lines, name):
        self.name = name
        clean = clean_lines(lines)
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
        # pair structure for min_n = 2 (filtered later by line length)
        pair_gi, pair_p, pair_q = [], [], []
        for li, arr in enumerate(clean):
            n = len(arr)
            off = self.offsets[li]
            for i in range(n - 1):
                if arr[i] is not None and arr[i + 1] is not None:
                    pair_gi.append(off + i)
                    pair_p.append(PIDX[position_class(i, n)])
                    pair_q.append(PIDX[position_class(i + 1, n)])
        self.pair_gi = np.array(pair_gi, dtype=np.int64)
        self.pair_p = np.array(pair_p, dtype=np.int64)
        self.pair_q = np.array(pair_q, dtype=np.int64)
        # line index of each pair
        line_of_pair = []
        for li, arr in enumerate(clean):
            n = len(arr)
            for i in range(n - 1):
                if arr[i] is not None and arr[i + 1] is not None:
                    line_of_pair.append(li)
        self.pair_line = np.array(line_of_pair, dtype=np.int64)
        # slots for reverse analysis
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
        # glyph ids of word edges
        last_chars = sorted({w[-1] for w in self.vocab})
        first_chars = sorted({w[0] for w in self.vocab})
        last_idx = {c: i for i, c in enumerate(last_chars)}
        first_idx = {c: i for i, c in enumerate(first_chars)}
        self.last_glyph = np.array([last_idx[w[-1]] for w in self.vocab], dtype=np.int64)
        self.first_glyph = np.array([first_idx[w[0]] for w in self.vocab], dtype=np.int64)
        self.n_last = len(last_chars)
        self.n_first = len(first_chars)
        self._pos_dist = {}

    # -------------------------------------------------------------- selectors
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
        """Full id -> pooled id (0 = UNK, 1.. by descending frequency)."""
        table = np.zeros(len(self.vocab), dtype=np.int64)
        keep = np.flatnonzero(self.counts >= min_count)
        for rank, wid in enumerate(keep):
            table[wid] = rank + 1
        return table

    # -------------------------------------------------------------- generators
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
        key = min_n
        if key in self._pos_dist:
            return self._pos_dist[key]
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
        self._pos_dist[key] = per_pos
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
            k = np.searchsorted(cum, u, side="right")
            k = np.clip(k, 0, len(vals) - 1)
            out[gi[sel]] = vals[k]
        return out


# ------------------------------------------------------------------ entropies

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
