#!/usr/bin/env python3
"""Shared utilities for the wave-8 T01-T03 audits (Voynich assault).

All inputs are read-only copies in ../data/. Nothing outside wave8/t-audits/
is ever written. No word is assigned a meaning: every token is an unread form.
"""
import csv
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.abspath(os.path.join(HERE, "..", "data"))

DIGRAPHS = ("cth", "ckh", "cph", "cfh", "ch", "sh")  # longest first
SEED = 20261216


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------
def load_tokens(name):
    """tokens_<name>.jsonl -> list of dicts (page, line, meta, tokens)."""
    path = os.path.join(DATA, "tokens_%s.jsonl" % name.lower())
    out = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            rec = json.loads(raw)
            out.append({
                "page": rec["page"],
                "line": rec["line"],
                "meta": rec.get("meta") or "",
                "tokens": [t.lower() for t in rec.get("tokens", [])],
            })
    return out


def is_paragraph(rec):
    """B6 convention: paragraph-type text line (meta contains P)."""
    return "P" in rec["meta"]


def load_section_map():
    path = os.path.join(DATA, "section_map.csv")
    out = {}
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[row["page"]] = row["S1"]
    return out


def currier_map(records):
    """Page -> Currier register from the $L tag of the page header line."""
    out = {}
    for rec in records:
        m = rec["meta"]
        # the header tag is carried on the page header line in the raw file;
        # tokens_*.jsonl keeps only locus meta, so parse from raw file instead.
        _ = m
    return out


def currier_from_raw(path):
    """Parse $L=A/$L=B from page header lines of an IVTFF file (read-only)."""
    import re
    out = {}
    cur = None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        m = re.match(r"^<([^>]+)>", line)
        if m and re.match(r"^f[0-9]+[rv]$", m.group(1)):
            cur = m.group(1)
            tag = re.search(r"\$L=([AB])", line)
            if tag:
                out[cur] = tag.group(1)
    return out


# ---------------------------------------------------------------------------
# Glyph inventories
# ---------------------------------------------------------------------------
def eva_greedy(word):
    """Greedy longest-match EVA glyph split (E1 rule)."""
    out = []
    i = 0
    while i < len(word):
        for d in DIGRAPHS:
            if word.startswith(d, i):
                out.append(d)
                i += len(d)
                break
        else:
            out.append(word[i])
            i += 1
    return out


def eva_single(word):
    """Every character its own unit (digraphs split)."""
    return list(word)


# one operationalisation of a stroke-minimal split: composite -> simpler EVA chars
STROKE_RULES = {
    "a": ["o", "i"],
    "d": ["o", "l"],
    "y": ["e", "i"],
    "q": ["o", "l"],
    "m": ["i", "n"],
}


def stroke_minimal(word, rules=None):
    if rules is None:
        rules = STROKE_RULES
    out = []
    for c in word:
        out.extend(rules.get(c, [c]))
    return out


def valid_units(units, allowed):
    return all(u in allowed for u in units)


def eva_allowed():
    return set("abcdefghijklmnopqrstuvwxyz") | set(DIGRAPHS)


def token_lines(records, splitter, allowed, para_only=True, min_words=1):
    """Records -> list of lines, each a list of glyph-unit lists (valid tokens only)."""
    lines = []
    for rec in records:
        if para_only and not is_paragraph(rec):
            continue
        toks = []
        for t in rec["tokens"]:
            u = splitter(t)
            if u and valid_units(u, allowed):
                toks.append(u)
        if len(toks) >= min_words:
            lines.append(toks)
    return lines


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------
def mi_codes(x, y, kx, ky):
    """Plug-in mutual information in bits for integer-coded paired samples."""
    n = len(x)
    if n == 0:
        return 0.0
    joint = np.bincount(x * ky + y, minlength=kx * ky).reshape(kx, ky).astype(np.float64)
    p = joint / n
    px = p.sum(axis=1)
    py = p.sum(axis=0)
    outer = np.outer(px, py)
    mask = p > 0
    return float(np.sum(p[mask] * np.log2(p[mask] / outer[mask])))


def encode(values):
    vocab = {}
    codes = np.fromiter((vocab.setdefault(v, len(vocab)) for v in values),
                       dtype=np.int64, count=len(values))
    return codes, len(vocab)


def dep_pairs(lines):
    """Adjacent word pairs within lines: A = last unit, B = first unit, line id."""
    a, b, lid = [], [], []
    for li, words in enumerate(lines):
        for i in range(len(words) - 1):
            a.append(words[i][-1])
            b.append(words[i + 1][0])
            lid.append(li)
    return a, b, np.asarray(lid, dtype=np.int64)


def permute_within_groups(rng, groups, values):
    """Permute values within each group (stable segment-preserving shuffle)."""
    order = np.argsort(groups + rng.random(len(values)), kind="stable")
    pos = np.argsort(groups, kind="stable")
    out = np.empty_like(values)
    out[pos] = values[order]
    return out


def sdep(lines, nperm=999, seed=SEED):
    """Delta_dep = I(A;B) - mean permutation null, with p and normalised variant."""
    a, b, lid = dep_pairs(lines)
    x, kx = encode(a)
    y, ky = encode(b)
    k = max(kx, ky)
    obs = mi_codes(x, y, k, k)
    rng = np.random.default_rng(seed)
    null = np.empty(nperm)
    for i in range(nperm):
        yp = permute_within_groups(rng, lid, y)
        null[i] = mi_codes(x, yp, k, k)
    ha = entropy(np.bincount(x, minlength=k))
    hb = entropy(np.bincount(y, minlength=k))
    return {
        "n_pairs": int(len(x)),
        "n_lines": int(len(lines)),
        "alphabet": int(k),
        "mi": obs,
        "null_mean": float(null.mean()),
        "null_sd": float(null.std(ddof=1)),
        "delta": float(obs - null.mean()),
        "norm": float((obs - null.mean()) / min(ha, hb)) if min(ha, hb) else float("nan"),
        "p": float((1 + np.sum(null >= obs)) / (nperm + 1)),
    }


def entropy(counts):
    n = counts.sum()
    if n <= 0:
        return 0.0
    p = counts[counts > 0] / n
    return float(-(p * np.log2(p)).sum())


def bootstrap_sdep(lines, null_mean, draws=500, seed=SEED):
    """Line bootstrap of the bias-corrected Delta_dep; 99% CI.

    The plug-in bias correction (null_mean) is estimated once from the full
    sample's permutation null and held fixed across resamples.
    """
    a, b, lid = dep_pairs(lines)
    codes, kk = encode(list(a) + list(b))
    xc = codes[: len(a)]
    yc = codes[len(a):]
    rng = np.random.default_rng(seed)
    nlines = len(lines)
    line_idx = [np.where(lid == li)[0] for li in range(nlines)]
    vals = np.empty(draws)
    for t in range(draws):
        pick = rng.integers(0, nlines, nlines)
        idx = np.concatenate([line_idx[i] for i in pick])
        vals[t] = mi_codes(xc[idx], yc[idx], kk, kk) - null_mean
    lo, hi = np.percentile(vals, [0.5, 99.5])
    return {"delta_mean": float(vals.mean()), "ci99": [float(lo), float(hi)]}


POSITIONS = ["first", "second", "middle", "penult", "last"]


def position_of(n):
    pos = ["middle"] * n
    pos[0] = "first"
    pos[1] = "second"
    pos[-2] = "penult"
    pos[-1] = "last"
    return pos


def nmi_table(tab):
    n = tab.sum()
    if n <= 0:
        return 0.0
    p = tab / n
    pc = p.sum(axis=1)
    pp = p.sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        outer = np.outer(pc, pp)
        mi = float(np.nansum(np.where(p > 0, p * np.log2(p / outer), 0.0)))
        hc = float(-np.nansum(np.where(pc > 0, pc * np.log2(pc), 0.0)))
        hp = float(-np.nansum(np.where(pp > 0, pp * np.log2(pp), 0.0)))
    return mi / math.sqrt(hc * hp) if hc > 0 and hp > 0 else 0.0


def f7b(lines, with_se=True):
    """Position NMI with last-glyph classes, n >= 5, plus jackknife SE over lines."""
    classes = {}
    pos_idx = {p: i for i, p in enumerate(POSITIONS)}
    lines5 = [ln for ln in lines if len(ln) >= 5]
    if not lines5:
        return {"nmi": float("nan"), "n_lines": 0, "n_words": 0, "se": float("nan")}
    glyph_ids = {}
    for line in lines5:
        for w in line:
            glyph_ids.setdefault(w[-1], len(glyph_ids))
    G = len(glyph_ids)
    n = len(lines5)
    pos_tab = np.zeros((n, 5, G), dtype=np.float64)
    for li, line in enumerate(lines5):
        pos = position_of(len(line))
        for wi, w in enumerate(line):
            pos_tab[li, pos_idx[pos[wi]], glyph_ids[w[-1]]] += 1
    total = pos_tab.sum(axis=0)
    obs = nmi_table(total)
    se = float("nan")
    if with_se:
        loo = np.array([nmi_table(total - pos_tab[i]) for i in range(n)])
        mean = loo.mean()
        se = math.sqrt((n - 1) / n * np.sum((loo - mean) ** 2))
    return {"nmi": obs, "n_lines": n, "n_words": int(total.sum()), "se": float(se)}


def h2(lines):
    """H(g_{i+1}|g_i) over within-word adjacent glyph pairs."""
    ids = {}
    pairs = []
    prev = []
    for line in lines:
        for w in line:
            for g1, g2 in zip(w[:-1], w[1:]):
                pairs.append((ids.setdefault(g1, len(ids)), ids.setdefault(g2, len(ids))))
                prev.append(g1)
    if not pairs:
        return float("nan")
    G = len(ids)
    arr = np.array(pairs)
    joint = np.zeros((G, G))
    np.add.at(joint, (arr[:, 0], arr[:, 1]), 1)
    n = joint.sum()
    pxy = joint / n
    pp = joint.sum(axis=1) / n
    with np.errstate(divide="ignore", invalid="ignore"):
        hxy = float(-np.nansum(np.where(pxy > 0, pxy * np.log2(pxy), 0.0)))
        hp = float(-np.nansum(np.where(pp > 0, pp * np.log2(pp), 0.0)))
    return hxy - hp


# ---------------------------------------------------------------------------
# Markov gain G (B8 definition, simplified faithful reimplementation)
# ---------------------------------------------------------------------------
def markov_gain(lines, nfold=5, seed=SEED, lambdas=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5,
                                                   0.6, 0.7, 0.8, 0.9, 0.95, 0.99)):
    rng = np.random.RandomState(seed)
    words = [w for line in lines for w in line]
    if len(words) < 50:
        return {"G": float("nan"), "fold_sd": float("nan"), "n_words": len(words)}
    # line-level folds
    gains = []
    nl = len(lines)
    order = rng.permutation(nl)
    fold_line = np.empty(nl, dtype=int)
    fold_line[order] = np.arange(nl) % nfold
    for f in range(nfold):
        train = [lines[i] for i in range(nl) if fold_line[i] != f]
        test = [lines[i] for i in range(nl) if fold_line[i] == f]
        # inner validation slice: 20% of training lines
        ntr = len(train)
        vidx = set(rng.choice(ntr, max(1, int(0.2 * ntr)), replace=False).tolist())
        inner = [train[i] for i in range(ntr) if i in vidx]
        core = [train[i] for i in range(ntr) if i not in vidx]
        vocab = {}
        counts = {}
        for line in core:
            for w in line:
                counts[w] = counts.get(w, 0) + 1
        vocab = {w for w, c in counts.items() if c >= 2}

        def mapw(line):
            return [w if w in vocab else "UNK" for w in line]

        core_m = [mapw(l) for l in core]
        inner_m = [mapw(l) for l in inner]
        test_m = [mapw(l) for l in test]
        uni = {}
        for line in core_m:
            for w in line:
                uni[w] = uni.get(w, 0) + 1
        N = sum(uni.values())
        V = len(uni)
        denom = N + 0.5 * V
        ud = {w: (c + 0.5) / denom for w, c in uni.items()}
        floor = 0.5 / denom
        bi = {}
        bt = {}
        for line in core_m:
            for i in range(1, len(line)):
                ctx, w = line[i - 1], line[i]
                bi[(ctx, w)] = bi.get((ctx, w), 0) + 1
                bt[ctx] = bt.get(ctx, 0) + 1

        def logloss(lines_m, lam):
            tot, n = 0.0, 0
            for line in lines_m:
                for i in range(1, len(line)):
                    ctx, w = line[i - 1], line[i]
                    pml = bi.get((ctx, w), 0) / bt[ctx] if bt.get(ctx) else 0.0
                    p = lam * pml + (1 - lam) * ud.get(w, floor)
                    tot -= math.log2(p)
                    n += 1
            return tot / n if n else float("nan")

        best_lam, best_ll = 0.0, logloss(inner_m, 0.0)
        for lam in lambdas[1:]:
            ll = logloss(inner_m, lam)
            if ll < best_ll:
                best_lam, best_ll = lam, ll
        g = logloss(test_m, 0.0) - logloss(test_m, best_lam)
        gains.append(g)
    gains = np.array(gains, dtype=float)
    return {"G": float(gains.mean()), "fold_sd": float(gains.std(ddof=1)),
            "n_words": len(words), "folds": gains.tolist()}
