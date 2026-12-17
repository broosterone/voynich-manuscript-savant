"""Shared code for B6 line grammar.

Suffix classes, position classes, contingency tables, effect sizes and the
three control generators (shuffle, word-bigram Markov, Timm/Schinner-style
self-citation).
"""
import re

import numpy as np

SUFFIXES = ["edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in"]
ORDER = sorted(SUFFIXES, key=len, reverse=True)
CLASSES = SUFFIXES + ["other"]
POSITIONS = ["first", "second", "middle", "penultimate", "last"]
CLEAN_RE = re.compile(r"^[a-z]{1,20}$")

_class_cache = {}


def suffix_class(word):
    cls = _class_cache.get(word)
    if cls is None:
        cls = "other"
        for s in ORDER:
            if word.endswith(s):
                cls = s
                break
        _class_cache[word] = cls
    return cls


def is_clean(word):
    return CLEAN_RE.match(word) is not None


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


CIDX = {c: i for i, c in enumerate(CLASSES)}
PIDX = {p: j for j, p in enumerate(POSITIONS)}


def position_counts(lines, min_n=5):
    """10 x 5 suffix-class x position counts over lines with n >= min_n tokens."""
    counts = np.zeros((len(CLASSES), len(POSITIONS)), dtype=np.int64)
    for rec in lines:
        toks = rec["tokens"]
        n = len(toks)
        if n < min_n:
            continue
        for i, w in enumerate(toks):
            if not is_clean(w):
                continue
            counts[CIDX[suffix_class(w)], PIDX[position_class(i, n)]] += 1
    return counts


def firstword_counts(lines):
    """10 x 2 suffix-class x (paragraph-initial, continuation) for first words."""
    counts = np.zeros((len(CLASSES), 2), dtype=np.int64)
    for rec in lines:
        if not rec["tokens"]:
            continue
        w = rec["tokens"][0]
        if not is_clean(w):
            continue
        j = 0 if rec["marker"] in "@*" else 1
        counts[CIDX[suffix_class(w)], j] += 1
    return counts


def continuation_only(lines):
    return [r for r in lines if r["marker"] not in "@*"]


def chi2_table(table):
    """Chi-square, dof, p, Cramer's V for a contingency table (zero rows/cols dropped)."""
    t = np.asarray(table, dtype=float)
    t = t[t.sum(1) > 0][:, t.sum(0) > 0]
    if t.size == 0 or t.shape[0] < 2 or t.shape[1] < 2:
        return {"chi2": float("nan"), "dof": 0, "p": float("nan"),
                "V": float("nan"), "N": float(np.asarray(table).sum())}
    n = t.sum()
    row = t.sum(1, keepdims=True)
    col = t.sum(0, keepdims=True)
    expected = row @ col / n
    chi2 = float(((t - expected) ** 2 / expected).sum())
    r, c = t.shape
    dof = (r - 1) * (c - 1)
    from scipy.stats import chi2 as chi2dist
    p = float(chi2dist.sf(chi2, dof))
    v = float(np.sqrt(chi2 / (n * min(r - 1, c - 1))))
    return {"chi2": chi2, "dof": dof, "p": p, "V": v, "N": float(n)}


def nmi(table):
    """Mutual information I(suffix; column) in bits, H(suffix), and I/H(suffix)."""
    t = np.asarray(table, dtype=float)
    n = t.sum()
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    p = t / n
    pr = p.sum(1, keepdims=True)
    pc = p.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(p > 0, p * np.log2(p / (pr @ pc)), 0.0)
    mi = float(terms.sum())
    h = float(-(np.where(pr > 0, pr * np.log2(pr), 0.0)).sum())
    return mi, h, (mi / h if h > 0 else float("nan"))


def residuals(table):
    """Standardized Pearson residuals."""
    t = np.asarray(table, dtype=float)
    n = t.sum()
    row = t.sum(1, keepdims=True)
    col = t.sum(0, keepdims=True)
    expected = row @ col / n
    with np.errstate(divide="ignore", invalid="ignore"):
        res = (t - expected) / np.sqrt(expected * (1 - row / n) * (1 - col / n))
    return res


def line_final_odds_ratios(table, eps=0.5):
    """OR_k = (k,last / k,middle) / (rest,last / rest,middle), +0.5 correction."""
    t = np.asarray(table, dtype=float) + eps
    j_last = PIDX["last"]
    j_mid = PIDX["middle"]
    ors = np.full(len(CLASSES), np.nan)
    for i in range(len(CLASSES)):
        k_last, k_mid = t[i, j_last], t[i, j_mid]
        rest_last = t[:, j_last].sum() - t[i, j_last] + eps
        rest_mid = t[:, j_mid].sum() - t[i, j_mid] + eps
        ors[i] = (k_last / k_mid) / (rest_last / rest_mid)
    return ors


# ---------------------------------------------------------------- generators

def gen_shuffle(lines, rng):
    """Permute words across all lines, preserving line lengths."""
    words = [w for rec in lines for w in rec["tokens"]]
    perm = rng.permutation(len(words))
    out = []
    k = 0
    for rec in lines:
        n = len(rec["tokens"])
        out.append({"tokens": [words[i] for i in perm[k:k + n]],
                    "marker": rec["marker"]})
        k += n
    return out


def gen_markov(lines, rng, lam=0.8):
    """Word-bigram Markov chain with unigram backoff, same line lengths."""
    uni, bi = {}, {}
    for rec in lines:
        prev = None
        for w in rec["tokens"]:
            uni[w] = uni.get(w, 0) + 1
            if prev is not None:
                bi[(prev, w)] = bi.get((prev, w), 0) + 1
            prev = w
    vocab = sorted(uni)
    ucounts = np.array([uni[w] for w in vocab], dtype=float)
    ucum = np.cumsum(ucounts / ucounts.sum())
    succ = {}
    for (a, b), c in bi.items():
        succ.setdefault(a, []).append((b, c))
    succ_p = {}
    for a, lst in succ.items():
        ws = np.array([b for b, _ in lst])
        ps = np.array([c for _, c in lst], dtype=float)
        succ_p[a] = (ws, np.cumsum(ps / ps.sum()))

    def draw(ctx):
        if ctx is not None and ctx in succ_p and rng.random() < lam:
            ws, cum = succ_p[ctx]
            return str(ws[np.searchsorted(cum, rng.random())])
        return vocab[int(np.searchsorted(ucum, rng.random()))]

    out = []
    for rec in lines:
        toks = []
        ctx = None
        for _ in range(len(rec["tokens"])):
            w = draw(ctx)
            toks.append(w)
            ctx = w
        out.append({"tokens": toks, "marker": rec["marker"]})
    return out


def gen_selfcite(lines, rng, seed_words, p_copy=0.25):
    """Timm/Schinner-style self-citation: cite produced words, recombine
    a prefix with the tail of another cited word, occasionally copy.

    Amendment (documented in REPORT.md): the citation pool is seeded with
    the first 200 distinct clean corpus words. A one-word seed provably
    freezes the final character forever (every donor tail ends with the same
    glyph), which makes the control degenerate.
    """
    seen = list(seed_words)
    out = []
    for rec in lines:
        toks = []
        for _ in range(len(rec["tokens"])):
            base = seen[int(rng.integers(len(seen)))]
            if rng.random() < p_copy or len(base) < 2:
                w = base
            else:
                w = base
                for _try in range(10):
                    c = int(rng.integers(1, len(base)))
                    donor = seen[int(rng.integers(len(seen)))]
                    d = int(rng.integers(0, len(donor)))
                    w = base[:c] + donor[d:]
                    if len(w) <= 12:
                        break
                w = w[:12]
            toks.append(w)
            seen.append(w)
        out.append({"tokens": toks, "marker": rec["marker"]})
    return out
