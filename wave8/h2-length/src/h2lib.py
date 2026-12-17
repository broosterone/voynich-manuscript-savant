"""H2 length control - shared code.

Corpora loading (G1 conventions), length classes, integer encoding of adjacent
pairs, and plug-in entropy / MI / CMI estimators with matched permutation nulls.

MI(X;Y)       = H(X) + H(Y) - H(X,Y)
CMI(X;Y | C)  = H(X|C) + H(Y|C) - H(X,Y|C),  H(.|C) = H(.,C) - H(C).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file  # noqa: E402

CLEAN_RE = re.compile(r"^[a-z]{1,20}$")
LEN_CAP = 10
COARSE_BINS = [(1, 3), (4, 5), (6, 7), (8, 99)]   # C1..C4


def is_prose(meta):
    return len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"


def load_zl_it(path):
    parsed = parse_file(str(path), "X")
    lines = []
    for page in parsed["page_order"]:
        for lineno in sorted(parsed["pages"][page]["lines"]):
            rec = parsed["pages"][page]["lines"][lineno]
            if not is_prose(rec["meta"]):
                continue
            lines.append([t.lower() for t in rec["tokens"]])
    return lines


def load_text_lines(path):
    with open(path, "r", encoding="utf-8") as fh:
        return [[t.lower() for t in raw.split()] for raw in fh]


def coarse_class(length):
    for k, (lo, hi) in enumerate(COARSE_BINS):
        if lo <= length <= hi:
            return k
    return len(COARSE_BINS) - 1


class Corpus:
    """Line-structured corpus with adjacent-pair tables."""

    def __init__(self, lines, name):
        self.name = name
        clean = [np.array([t if CLEAN_RE.match(t) else None for t in toks], dtype=object)
                 for toks in lines]
        clean = [a for a in clean if len(a) > 0]
        words = [w for arr in clean for w in arr if w is not None]
        values, counts = np.unique(np.array(words, dtype=object), return_counts=True)
        order = sorted(zip(values.tolist(), counts.tolist()), key=lambda t: (-t[1], t[0]))
        self.vocab = [w for w, _ in order]
        self.counts = np.array([c for _, c in order], dtype=np.int64)
        self.word_id = {w: i for i, w in enumerate(self.vocab)}
        self.lengths = np.array([len(a) for a in clean], dtype=np.int64)
        self.offsets = np.concatenate([[0], np.cumsum(self.lengths)])
        n_slots = int(self.lengths.sum())
        self.slot_w = np.full(n_slots, -1, dtype=np.int64)
        self.slot_line = np.repeat(np.arange(len(clean)), self.lengths)
        for li, arr in enumerate(clean):
            off = self.offsets[li]
            for i, w in enumerate(arr):
                if w is not None:
                    self.slot_w[off + i] = self.word_id[w]
        self.n_lines = len(clean)
        # word lengths in characters
        self.wlen = np.array([len(w) for w in self.vocab], dtype=np.int64)
        # edge glyphs
        last_chars = sorted({w[-1] for w in self.vocab})
        first_chars = sorted({w[0] for w in self.vocab})
        self.last_glyph = np.array([last_chars.index(w[-1]) for w in self.vocab], dtype=np.int64)
        self.first_glyph = np.array([first_chars.index(w[0]) for w in self.vocab], dtype=np.int64)
        self.n_last, self.n_first = len(last_chars), len(first_chars)
        # pairs of adjacent clean slots inside a line
        px = []
        for li in range(self.n_lines):
            off, n = self.offsets[li], self.lengths[li]
            for i in range(n - 1):
                if self.slot_w[off + i] >= 0 and self.slot_w[off + i + 1] >= 0:
                    px.append(off + i)
        px = np.array(px, dtype=np.int64)
        self.pair_line = self.slot_line[px]
        self.pair_y = self.slot_w[px + 1]
        self.pair_x = self.slot_w[px]
        self.pair_lx = np.minimum(self.wlen[self.pair_x], LEN_CAP)
        self.pair_ly = np.minimum(self.wlen[self.pair_y], LEN_CAP)
        self.pair_a = self.last_glyph[self.pair_x]
        self.pair_b = self.first_glyph[self.pair_y]
        self.pair_slot = px
        # pooled vocabulary (count >= 5)
        self.pool = np.zeros(len(self.vocab), dtype=np.int64)
        keep = np.flatnonzero(self.counts >= 5)
        for rank, wid in enumerate(keep):
            self.pool[wid] = rank + 1
        self.V = int(len(keep)) + 1

    # --------------------------------------------------------------- subsets
    def pair_mask(self, min_n):
        return self.lengths[self.pair_line] >= min_n

    def slot_mask(self, min_n):
        return self.lengths[self.slot_line] >= min_n

    def pair_arrays(self, min_n):
        m = self.pair_mask(min_n)
        return (self.pair_x[m], self.pair_y[m], self.pair_lx[m], self.pair_ly[m],
                self.pair_a[m], self.pair_b[m], self.pair_slot[m])

    def slots(self, min_n):
        m = self.slot_mask(min_n)
        return np.flatnonzero(m)

    def clean_slots(self, min_n):
        """Slot indices of clean tokens in lines with n >= min_n."""
        m = self.slot_mask(min_n) & (self.slot_w >= 0)
        return np.flatnonzero(m)


# ---------------------------------------------------------------- entropies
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


def cond_entropy(x, c):
    return entropy(composite(c, x)) - entropy(c)


# ---------------------------------------------------------------- nulls
def shuffle_within_groups(rng, values, groups):
    """Random permutation of values within each group (groups as sorted blocks)."""
    r = rng.random(len(values))
    order = np.lexsort((r, groups))
    out = np.empty_like(values)
    out[order] = values
    return out


def pvalue(obs, draws):
    draws = np.asarray(draws)
    return float((1 + np.sum(draws >= obs)) / (1 + len(draws)))



def suffix2(word):
    return word[-2:] if len(word) >= 2 else word


def eva_suffix_class(word):
    """B6 EVA suffix scheme (same list as G1)."""
    for s in ["edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in"]:
        if word.endswith(s):
            return s
    return "other"

def length_class_ids(lengths_exact):
    return np.array([coarse_class(int(v)) for v in lengths_exact], dtype=np.int64)
