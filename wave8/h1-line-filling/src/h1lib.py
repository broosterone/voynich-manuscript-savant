"""H1 line-filling: corpora, lexicon, packing generators, statistics.

Conventions copied from B6/G1/G3: IVTFF P lines, clean tokens ^[a-z]{1,20}$,
B6 suffix classes, B6 position classes, greedy EVA glyph split, plug-in MI.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ivtff import parse_file  # noqa: E402
import vstats  # noqa: E402

CLEAN_RE = re.compile(r"^[a-z]{1,20}$")
SUFFIXES = ("edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in")
SUFFIX_NAMES = SUFFIXES + ("other",)
POSITIONS = ("first", "second", "middle", "penultimate", "last")
PIDX = {p: i for i, p in enumerate(POSITIONS)}


def is_prose(meta):
    return len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"


def suffix_class(word):
    for s in SUFFIXES:
        if word.endswith(s):
            return s
    return "other"


def position_class(i, n):
    if i == 0:
        return "first"
    if i == 1:
        return "second"
    if i == n - 1:
        return "last"
    if i == n - 2:
        return "penultimate"
    return "middle"


def position_class3(i, n):
    if i == 0:
        return "first"
    if i == n - 1:
        return "last"
    return "middle"


def load_corpus(path, name):
    """P lines of one IVTFF file: tokens, widths, paragraph-end flags."""
    parsed = parse_file(str(path), name)
    lines = []
    for page in parsed["page_order"]:
        for lineno in sorted(parsed["pages"][page]["lines"]):
            rec = parsed["pages"][page]["lines"][lineno]
            if not is_prose(rec["meta"]):
                continue
            toks = [t.lower() for t in rec["tokens"]]
            if not toks:
                continue
            lines.append({
                "tokens": toks,
                "width": sum(len(t) for t in toks) + (len(toks) - 1),
                "endmark": "<$>" in rec["raw"],
            })
    return lines


class Text:
    """Type-indexed representation of one text (observed or generated).

    lines: list of int arrays, -1 for a dirty/empty slot.
    """

    def __init__(self, lines, vocab):
        self.vocab = list(vocab)
        self.vindex = {w: i for i, w in enumerate(self.vocab)}
        self.lines = lines
        self.V = len(self.vocab)

    @classmethod
    def observed(cls, records):
        vocab = sorted({t for r in records for t in r["tokens"] if CLEAN_RE.match(t)})
        vindex = {w: i for i, w in enumerate(vocab)}
        lines = []
        for r in records:
            arr = np.array([vindex.get(t, -1) for t in r["tokens"]], dtype=np.int64)
            lines.append(arr)
        return cls(lines, vocab)

    def token_counts(self):
        c = np.zeros(self.V, dtype=np.int64)
        for arr in self.lines:
            ok = arr[arr >= 0]
            c += np.bincount(ok, minlength=self.V)
        return c

    def unigram(self):
        c = self.token_counts().astype(np.float64)
        return c / c.sum()

    def n_words(self):
        return int(sum((arr >= 0).sum() for arr in self.lines))


class Lexicon:
    """Word-level generator source: types, frequencies, lengths, suffix, glyphs."""

    def __init__(self, text: Text):
        counts = text.token_counts()
        keep = counts > 0
        self.types = [w for w, k in zip(text.vocab, keep) if k]
        cnt = counts[keep].astype(np.float64)
        self.counts = cnt
        self.probs = cnt / cnt.sum()
        self.cum = np.cumsum(self.probs)
        self.lengths = np.array([len(w) for w in self.types], dtype=np.int64)
        self.suffix = np.array([SUFFIX_NAMES.index(suffix_class(w)) for w in self.types], dtype=np.int64)
        gl = [vstats.split_glyphs(w) for w in self.types]
        self.glyphs = gl
        # h2 matrices
        pair_ids, prev_ids = {}, {}
        pairs, prevs = [], []
        for t, gs in enumerate(gl):
            pc, qc = {}, {}
            for x, y in zip(gs, gs[1:]):
                pc[(x, y)] = pc.get((x, y), 0) + 1
            for x in gs[:-1]:
                qc[x] = qc.get(x, 0) + 1
            for key, c in pc.items():
                pairs.append((t, pair_ids.setdefault(key, len(pair_ids)), c))
            for key, c in qc.items():
                prevs.append((t, prev_ids.setdefault(key, len(prev_ids)), c))
        self.pair_mat = np.zeros((len(self.types), max(1, len(pair_ids))), dtype=np.float64)
        self.prev_mat = np.zeros((len(self.types), max(1, len(prev_ids))), dtype=np.float64)
        for t, j, c in pairs:
            self.pair_mat[t, j] = c
        for t, j, c in prevs:
            self.prev_mat[t, j] = c
        # shared glyph codes for first/last glyph
        gvocab = {}
        self.first = np.empty(len(self.types), dtype=np.int64)
        self.last = np.empty(len(self.types), dtype=np.int64)
        for t, gs in enumerate(gl):
            self.first[t] = gvocab.setdefault(gs[0], len(gvocab))
            self.last[t] = gvocab.setdefault(gs[-1], len(gvocab))
        self.k = len(gvocab)
        # length-first sampler tables
        lens = np.array([len(w) for w in self.types], dtype=np.int64)
        self.len_values = np.unique(lens)
        self.len_probs = np.array([(self.probs[lens == L]).sum() for L in self.len_values])
        self.len_probs /= self.len_probs.sum()
        self.len_cum = np.cumsum(self.len_probs)
        self.by_len = {int(L): np.flatnonzero(lens == L) for L in self.len_values}
        self.shortest = int(np.argmin(self.lengths))


def _draw_unigram(lex, n, rng):
    return np.searchsorted(lex.cum, rng.random(n), side="right").clip(0, len(lex.types) - 1)


def _draw_length_first(lex, n, rng):
    li = np.searchsorted(lex.len_cum, rng.random(n), side="right").clip(0, len(lex.len_values) - 1)
    out = np.empty(n, dtype=np.int64)
    for j in range(len(lex.len_values)):
        sel = np.flatnonzero(li == j)
        if len(sel) == 0:
            continue
        cand = lex.by_len[int(lex.len_values[j])]
        out[sel] = cand[rng.integers(0, len(cand), size=len(sel))]
    return out


def gen_lines(lex, widths, rng, mode="cut"):
    """Packing generators. Returns list of int arrays (type ids)."""
    if mode == "uni":
        out = []
        for W in widths:  # widths are slot counts here (reused argument)
            out.append(_draw_unigram(lex, int(W), rng))
        return out
    draw = _draw_length_first if mode == "len" else _draw_unigram
    out = []
    buf = draw(lex, 0, rng)
    pos = 0
    pending = None
    for W in widths:
        words = []
        wsum = 0
        if pending is not None:  # carry-over: the word that did not fit starts the line
            words.append(pending)
            wsum = int(lex.lengths[pending])
            pending = None
        while True:
            if pos >= len(buf):
                buf = draw(lex, 1024, rng)
                pos = 0
            t = int(buf[pos])
            pos += 1
            L = int(lex.lengths[t])
            add = L + (1 if words else 0)
            if wsum + add <= W:
                words.append(t)
                wsum += add
            elif mode == "over":
                words.append(t)
                break
            else:
                if mode == "carry":
                    pending = t
                break
            if mode == "over" and wsum >= W:
                break
        if not words:
            words = [lex.shortest]
        out.append(np.array(words, dtype=np.int64))
    return out


def register_stats(lines, lex):
    """B6 10x5 table on lines with n>=5 slots; V, NMI, last-vs-middle V, per-suffix ORs."""
    tab = np.zeros((len(SUFFIX_NAMES), len(POSITIONS)), dtype=np.int64)
    for arr in lines:
        n = len(arr)
        if n < 5:
            continue
        for i, t in enumerate(arr):
            if t < 0:
                continue
            tab[lex.suffix[t], PIDX[position_class(i, n)]] += 1
    return table_stats(tab)


def table_stats(tab):
    n = tab.sum()
    if n == 0:
        return None
    rows = tab.sum(axis=1, keepdims=True)
    cols = tab.sum(axis=0, keepdims=True)
    exp = rows @ cols / n
    with np.errstate(divide="ignore", invalid="ignore"):
        chi2 = np.nansum((tab - exp) ** 2 / np.where(exp > 0, exp, np.nan))
    r, c = tab.shape
    V = float(np.sqrt(chi2 / (n * (min(r, c) - 1))))
    # NMI = I/H(suffix)
    p = tab / n
    pr = p.sum(axis=1)
    pc = p.sum(axis=0)
    nz = p > 0
    mi = float((p[nz] * np.log2(p[nz] / (pr[:, None] * pc[None, :])[nz])).sum())
    h_suf = vstats.entropy(pr)
    nmi = mi / h_suf if h_suf > 0 else 0.0
    # last vs middle 2-column table
    last = tab[:, PIDX["last"]]
    mid = tab[:, PIDX["middle"]]
    t2 = np.stack([last, mid], axis=1)
    V_lm = float(_cramer(t2))
    # per-suffix odds ratios last vs middle (Haldane)
    a = last + 0.5
    b = mid + 0.5
    c = last.sum() - last + 0.5
    d = mid.sum() - mid + 0.5
    ors = (a * d) / (b * c)
    return {"N": int(n), "V": V, "NMI": float(nmi), "MI_bits": mi, "H_suffix": float(h_suf),
            "V_last_middle": V_lm, "chi2": float(chi2),
            "OR_last_middle": {s: float(o) for s, o in zip(SUFFIX_NAMES, ors)},
            "last_counts": {s: int(v) for s, v in zip(SUFFIX_NAMES, last)},
            "middle_counts": {s: int(v) for s, v in zip(SUFFIX_NAMES, mid)}}


def _cramer(tab):
    n = tab.sum()
    if n == 0 or min(tab.shape) < 2:
        return 0.0
    rows = tab.sum(axis=1, keepdims=True)
    cols = tab.sum(axis=0, keepdims=True)
    exp = rows @ cols / n
    chi2 = np.nansum((tab - exp) ** 2 / np.where(exp > 0, exp, np.nan))
    return np.sqrt(chi2 / (n * (min(tab.shape) - 1)))


def pos_nmi3(lines, lex):
    """G3 scheme: first/middle/last over lines n>=2, suffix class vs position."""
    tab = np.zeros((len(SUFFIX_NAMES), 3), dtype=np.int64)
    for arr in lines:
        n = len(arr)
        if n < 2:
            continue
        for i, t in enumerate(arr):
            if t < 0:
                continue
            p = position_class3(i, n)
            tab[lex.suffix[t], 0 if p == "first" else (2 if p == "last" else 1)] += 1
    n = tab.sum()
    if n == 0:
        return {"NMI": 0.0, "V": 0.0}
    p = tab / n
    pr = p.sum(axis=1)
    pc = p.sum(axis=0)
    nz = p > 0
    mi = float((p[nz] * np.log2(p[nz] / (pr[:, None] * pc[None, :])[nz])).sum())
    h = vstats.entropy(pr)
    return {"NMI": float(mi / h) if h > 0 else 0.0, "V": float(_cramer(tab)), "MI_bits": mi}


def sdep_stats(lines, lex, n_perm, rng):
    """E1/G3 S_dep: I(last glyph w_i; first glyph w_{i+1}) minus within-line shuffle mean."""
    pi, pj, groups = [], [], []
    for li, arr in enumerate(lines):
        n = len(arr)
        for i in range(n - 1):
            if arr[i] >= 0 and arr[i + 1] >= 0:
                pi.append(i)
                pj.append(i + 1)
                groups.append(li)
    if not pi:
        return {"obs": 0.0, "null_mean": 0.0, "delta": 0.0, "p": 1.0, "n_pairs": 0}
    # flat offsets: build per-line offsets
    offs = np.concatenate([[0], np.cumsum([len(a) for a in lines])]).astype(np.int64)
    pi = np.array(pi) + offs[np.array(groups)]
    pj = np.array(pj) + offs[np.array(groups)]
    flat = np.concatenate(lines).astype(np.int64)
    a = lex.last[np.maximum(flat[pi], 0)]
    b = lex.first[np.maximum(flat[pj], 0)]
    k = lex.k
    obs = vstats.mi_pairs(a, b, k)
    groups = np.asarray(groups)
    orig = np.argsort(groups, kind="stable")
    null = np.empty(n_perm, dtype=np.float64)
    for j in range(n_perm):
        perm = np.lexsort((rng.random(len(b)), groups))
        shuf = np.empty_like(b)
        shuf[orig] = b[perm]
        null[j] = vstats.mi_pairs(a, shuf, k)
    return {"obs": float(obs), "null_mean": float(null.mean()),
            "delta": float(obs - null.mean()),
            "p": float((1 + np.sum(null >= obs)) / (n_perm + 1)),
            "n_pairs": int(len(pi))}


def h2_stat(lines, lex):
    c = np.zeros(len(lex.types), dtype=np.float64)
    for arr in lines:
        ok = arr[arr >= 0]
        c += np.bincount(ok, minlength=len(lex.types))
    if c.sum() == 0:
        return 0.0
    return float(vstats.entropy(c @ lex.pair_mat) - vstats.entropy(c @ lex.prev_mat))
