#!/usr/bin/env python3
"""M5 context cipher: shared library.

All definitions are fixed in ../PRE-REGISTRATION.md. Metric conventions follow
wave2/e1-bounds (S_dep), wave5/c7-ciphers (h2, position NMI) and
wave2/b6-line-grammar (suffix classes / positions). Code re-derived from those
modules for glyph-list input; the originals are imported read-only only in the
cross-check script.
"""
from __future__ import annotations

import math

import numpy as np

SEED = 20261216
END = -1
POSITIONS = ("first", "second", "middle", "penult", "last")
EVA_MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")
SUFFIXES = ("edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in")


# --------------------------------------------------------------------------
# Corpora
# --------------------------------------------------------------------------
def load_lines(path):
    """Whitespace text -> lines of lowercase a-z words (empty lines dropped)."""
    lines = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            ws = []
            for tok in raw.split():
                w = "".join(ch for ch in tok.lower() if "a" <= ch <= "z")
                if w:
                    ws.append(w)
            if ws:
                lines.append(ws)
    return lines


def split_glyphs(tok):
    """EVA greedy longest-match split (same rule as E1/C7)."""
    out, i = [], 0
    while i < len(tok):
        for g in EVA_MULTI:
            if tok.startswith(g, i):
                out.append(g)
                i += len(g)
                break
        else:
            out.append(tok[i])
            i += 1
    return out


def letters_to_glyphs(lines):
    """Letter-alphabet lines -> lines of glyph lists (one letter per glyph)."""
    return [[list(w) for w in ln] for ln in lines]


def eva_to_glyphs(lines):
    return [[split_glyphs(w) for w in ln] for ln in lines]


# --------------------------------------------------------------------------
# Context structure
# --------------------------------------------------------------------------
def context_words(lines, cross_lines=True):
    """Lines of words of [letter, following-letter] pairs.

    cross_lines=True: the following letter is the next letter of the continuous
    stream (spaces and line breaks crossed); the final letter has END.
    cross_lines=False: the following letter is the next letter of the same line;
    every line-final letter has END.
    """
    out = []
    for ln in lines:
        out.append([[[ch, None] for ch in w] for w in ln])
    if cross_lines:
        seq = [pos for ln in out for w in ln for pos in w]
        for i in range(len(seq) - 1):
            seq[i][1] = seq[i + 1][0]
        if seq:
            seq[-1][1] = END
    else:
        for ln in out:
            s = [pos for w in ln for pos in w]
            for i in range(len(s) - 1):
                s[i][1] = s[i + 1][0]
            if s:
                s[-1][1] = END
    return out


def context_words_word_internal(lines):
    """Control variant V-WORD: context never crosses a word boundary."""
    out = []
    for ln in lines:
        ol = []
        for w in ln:
            ow = [[ch, None] for ch in w]
            for i in range(len(ow) - 1):
                ow[i][1] = ow[i + 1][0]
            if ow:
                ow[-1][1] = END
            ol.append(ow)
        out.append(ol)
    return out


def following_counts(words):
    cnt = {}
    for ln in words:
        for w in ln:
            for _p, q in w:
                if q != END:
                    cnt[q] = cnt.get(q, 0) + 1
    return cnt


def rank_letters(words):
    cnt = following_counts(words)
    return sorted(cnt, key=lambda x: (-cnt[x], x))


def class_map(order, C):
    """class(q) = min(rank(q), C-1); END gets class C."""
    m = {q: min(i, C - 1) for i, q in enumerate(order)}
    m[END] = C
    return m


# --------------------------------------------------------------------------
# Codebooks and encoding
# --------------------------------------------------------------------------
def build_codebook(words, cell_of, h=1):
    """Disjoint glyph groups per (letter, class) cell, h glyphs each.

    cell_of(p, q) -> hashable cell label. Returns (book, K) with
    book[cell] = list of glyph ids.
    """
    cells = set()
    for ln in words:
        for w in ln:
            for p, q in w:
                cells.add(cell_of(p, q))
    book, gid = {}, 0
    for c in sorted(cells):
        book[c] = list(range(gid, gid + h))
        gid += h
    return book, gid


def encode(words, cell_of, book, rng):
    out = []
    for ln in words:
        ol = []
        for w in ln:
            ow = []
            for p, q in w:
                gs = book[cell_of(p, q)]
                ow.append(gs[int(rng.integers(len(gs)))])
            ol.append(ow)
        out.append(ol)
    return out


def encode_homophonic(lines, rng, K):
    """Context-free homophonic baseline (C7 allocation rule).

    n_h(l) = max(1, round(K p_l)) homophones per letter, drawn uniformly per
    occurrence. Returns (glyph lines, actual K, per-letter counts).
    """
    cnt = {}
    for ln in lines:
        for w in ln:
            for ch in w:
                cnt[ch] = cnt.get(ch, 0) + 1
    tot = sum(cnt.values())
    counts = {l: max(1, round(K * cnt[l] / tot)) for l in sorted(cnt)}
    book, gid = {}, 0
    for l in sorted(counts):
        book[l] = list(range(gid, gid + counts[l]))
        gid += counts[l]
    out = []
    for ln in lines:
        ol = []
        for w in ln:
            ow = []
            for ch in w:
                gs = book[ch]
                ow.append(gs[int(rng.integers(len(gs)))])
            ol.append(ow)
        out.append(ol)
    return out, gid, counts


def shuffle_within_lines(lines, rng):
    """Keep word lengths, shuffle all letters of each line."""
    out = []
    for ln in lines:
        letters = [c for w in ln for c in w]
        rng.shuffle(letters)
        ol, i = [], 0
        for w in ln:
            ol.append("".join(letters[i:i + len(w)]))
            i += len(w)
        out.append(ol)
    return out


# --------------------------------------------------------------------------
# Metrics
# --------------------------------------------------------------------------
def entropy(counts):
    counts = np.asarray(counts, dtype=float)
    tot = counts.sum()
    if tot <= 0:
        return 0.0
    p = counts[counts > 0] / tot
    return float(-(p * np.log2(p)).sum())


def mi_pairs(a, b, k):
    n = len(a)
    if n < 2:
        return 0.0
    joint = np.bincount(a * k + b, minlength=k * k).reshape(k, k).astype(float)
    pa = joint.sum(1) / n
    pb = joint.sum(0) / n
    pj = joint / n
    nz = pj > 0
    return float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())


def within_group_shuffle(values, groups, rng):
    o1 = np.lexsort((rng.random(len(values)), groups))
    o2 = np.lexsort((rng.random(len(values)), groups))
    out = np.empty_like(values)
    out[o1] = values[o2]
    return out


def encode_seq(seq):
    vocab = {}
    out = []
    for x in seq:
        if x not in vocab:
            vocab[x] = len(vocab)
        out.append(vocab[x])
    return np.array(out, dtype=int), len(vocab)


def s_dep(words, n_perm=999, seed=SEED):
    """Within-line boundary dependence (E1 S_dep)."""
    a, b, gid = [], [], []
    for li, ln in enumerate(words):
        for w1, w2 in zip(ln, ln[1:]):
            if w1 and w2:
                a.append(w1[-1])
                b.append(w2[0])
                gid.append(li)
    if not a:
        return {"delta": float("nan"), "obs": 0.0, "null_mean": 0.0, "p": float("nan"),
                "n_pairs": 0, "H_a": 0.0, "H_b": 0.0, "norm": float("nan")}
    a, ka = encode_seq(a)
    b, kb = encode_seq(b)
    k = max(ka, kb)
    groups = np.asarray(gid, dtype=np.int64)
    rng = np.random.default_rng(seed)
    obs = mi_pairs(a, b, k)
    null = np.empty(n_perm)
    for i in range(n_perm):
        null[i] = mi_pairs(a, within_group_shuffle(b, groups, rng), k)
    ha = entropy(np.bincount(a, minlength=k))
    hb = entropy(np.bincount(b, minlength=k))
    delta = float(obs - null.mean())
    return {"delta": delta, "obs": float(obs), "null_mean": float(null.mean()),
            "null_sd": float(null.std(ddof=1)) if n_perm > 1 else float("nan"),
            "p": float((1 + np.sum(null >= obs)) / (n_perm + 1)),
            "n_pairs": int(len(a)), "H_a": ha, "H_b": hb,
            "norm": float(delta / min(ha, hb)) if min(ha, hb) > 0 else float("nan")}


def h2(words):
    """(h1, h2) = H(g) and H(g_{i+1} | g_i) over within-word glyph pairs."""
    uni, bi, prev = {}, {}, {}
    for gs in words:
        for g in gs:
            uni[g] = uni.get(g, 0) + 1
        for x, y in zip(gs, gs[1:]):
            bi[(x, y)] = bi.get((x, y), 0) + 1
            prev[x] = prev.get(x, 0) + 1
    return entropy(list(uni.values())), entropy(list(bi.values())) - entropy(list(prev.values()))


def nmi_from_codes(a, b):
    a = np.asarray(a, dtype=int)
    b = np.asarray(b, dtype=int)
    ka, kb = int(a.max()) + 1, int(b.max()) + 1
    joint = np.zeros((ka, kb))
    np.add.at(joint, (a, b), 1)
    n = joint.sum()
    pa = joint.sum(1) / n
    pb = joint.sum(0) / n
    pj = joint / n
    nz = pj > 0
    mi = float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())
    hs, hp = entropy(joint.sum(1)), entropy(joint.sum(0))
    return {"NMI": mi / math.sqrt(hs * hp) if hs and hp else float("nan"),
            "MI": mi, "H_s": hs, "H_p": hp, "N_pos": int(n), "n_classes": ka}


def position_rows(words, min_words=5):
    """(word glyph list, position label) for lines with >= min_words words."""
    S, P = [], []
    for ln in words:
        n = len(ln)
        if n < min_words:
            continue
        for i, w in enumerate(ln):
            if i == 0:
                pos = "first"
            elif i == 1:
                pos = "second"
            elif i == n - 1:
                pos = "last"
            elif i == n - 2:
                pos = "penult"
            else:
                pos = "middle"
            S.append(w)
            P.append(pos)
    return S, P


def position_nmi(words, scheme="lastglyph", suffix_of=None):
    """F7: I(class; position)/sqrt(H(class) H(position)).

    scheme 'lastglyph': class = last glyph of the word (F7b, all corpora).
    scheme 'suffix': class = suffix_of(word string) (F7a, EVA only).
    """
    S, P = position_rows(words)
    if not S:
        return {"NMI": float("nan"), "MI": 0.0, "H_s": 0.0, "H_p": 0.0,
                "N_pos": 0, "n_classes": 0}
    if scheme == "lastglyph":
        cls = [w[-1] for w in S]
    elif scheme == "suffix":
        cls = [suffix_of("".join(str(g) for g in w)) for w in S]
    else:
        raise ValueError(scheme)
    cats = sorted(set(cls))
    ci = {c: i for i, c in enumerate(cats)}
    pi = {p: i for i, p in enumerate(POSITIONS)}
    return nmi_from_codes([ci[x] for x in cls], [pi[x] for x in P])


def suffix_class(w):
    for s in SUFFIXES:
        if w.endswith(s) and len(w) > len(s):
            return s
    return "other"


# --------------------------------------------------------------------------
# Greedy minimal-key refinement (Experiment B)
# --------------------------------------------------------------------------
def greedy_refinement(words, steps=40, n_perm=199, seed=SEED, verbose=False):
    """Split the most frequent group by its most frequent following letter.

    Deterministic; one new glyph per step. Returns a list of records
    {K, S_dep, split} for step 0 (C=1) to step 'steps'.
    """
    qvals = sorted({q for ln in words for w in ln for _p, q in w if q != END}) + [END]
    letters = sorted({p for ln in words for w in ln for p, _q in w})
    pq = {}
    for ln in words:
        for w in ln:
            for p, q in w:
                pq[(p, q)] = pq.get((p, q), 0) + 1
    parts = {p: [frozenset(qvals)] for p in letters}

    def group_count(p, Q):
        return sum(pq.get((p, q), 0) for q in Q)

    def current_book():
        book, gid = {}, 0
        for p in letters:
            for Q in parts[p]:
                book[(p, Q)] = gid
                gid += 1
        return book, gid

    def cell_of(p, q):
        for Q in parts[p]:
            if q in Q:
                return (p, Q)
        raise KeyError((p, q))

    rng = np.random.default_rng(seed)
    records = []
    for step in range(steps + 1):
        book, K = current_book()
        enc = encode(words, cell_of, {c: [g] for c, g in book.items()}, rng)
        res = s_dep(enc, n_perm=n_perm, seed=seed)
        rec = {"K": K, "S_dep": res["delta"], "p": res["p"],
               "h2": h2([w for ln in enc for w in ln])[1],
               "F7b": position_nmi(enc)["NMI"]}
        records.append(rec)
        if verbose:
            print(step, K, round(res["delta"], 4))
        if step == steps:
            break
        # most frequent group; ties: smaller p, then smaller sorted Q
        best = None
        for p in letters:
            for Q in parts[p]:
                key = (-group_count(p, Q), p, tuple(sorted(Q, key=str)))
                if best is None or key < best[0]:
                    best = (key, p, Q)
        _key, p, Q = best
        qs = sorted(Q, key=lambda q: (-pq.get((p, q), 0), str(q)))
        qstar = qs[0]
        Q2 = frozenset(q for q in Q if q != qstar)
        parts[p] = [x for x in parts[p] if x != Q] + [frozenset([qstar]), Q2]
        rec_split = {"p": p, "q": qstar, "from_size": len(Q)}
        records[-1]["split"] = rec_split
    return records
