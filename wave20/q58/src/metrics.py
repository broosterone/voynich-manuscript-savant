#!/usr/bin/env python3
"""Q58 metrics: the ten C4 features plus corpus loaders.

Adapted from wave3/c4-battery/src/features.py (same definitions, same
constants), so that the Q58 audit is numerically comparable with C4.
"""
import math
import re
from pathlib import Path

import numpy as np

import ivtff

HERE = Path(__file__).resolve().parent
WAVE = HERE.parent
PROJ = WAVE.parent.parent
SEED = 20261216
NPERM = 199
EVA_MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")
SUFFIXES = ("edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in")
FEATURES = ["F1_h2", "F2_Hword", "F3_zipf", "F4_mi_within", "F5_mi_break",
            "F6_edge", "F7_pos_nmi", "F8_hapax", "F9_h1", "F10_mean_len"]
P_META = re.compile(r"^[@+=&*]P")


def split_glyphs(tok):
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


def entropy(counts):
    counts = np.asarray(counts, dtype=float)
    total = counts.sum()
    if total <= 0:
        return 0.0
    p = counts[counts > 0] / total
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


def cmi_buckets(f, l, bucket, k):
    n = len(f)
    total = 0.0
    for val in np.unique(bucket):
        m = bucket == val
        if m.sum() < 2:
            continue
        total += m.sum() / n * mi_pairs(f[m], l[m], k)
    return float(total)


def within_group_shuffle(values, groups, rng):
    o1 = np.lexsort((rng.random(len(values)), groups))
    o2 = np.lexsort((rng.random(len(values)), groups))
    out = np.empty_like(values)
    out[o1] = values[o2]
    return out


def char_entropies(words):
    uni, bi, prev = {}, {}, {}
    for gs in words:
        for g in gs:
            uni[g] = uni.get(g, 0) + 1
        for x, y in zip(gs, gs[1:]):
            bi[(x, y)] = bi.get((x, y), 0) + 1
            prev[x] = prev.get(x, 0) + 1
    h1 = entropy(list(uni.values()))
    h2 = entropy(list(bi.values())) - entropy(list(prev.values()))
    return h1, h2


def zipf_slope(word_counts, max_rank=1000):
    counts = np.sort(np.asarray(list(word_counts.values()), dtype=float))[::-1]
    r = min(max_rank, len(counts))
    if r < 3:
        return float("nan")
    ranks = np.arange(1, r + 1, dtype=float)
    return float(abs(np.polyfit(np.log10(ranks), np.log10(counts[:r]), 1)[0]))


def boundary_pairs(lines, glyphs_of):
    a, b, line_id = [], [], []
    for li, ln in enumerate(lines):
        ws = [glyphs_of(w) for w in ln]
        for w1, w2 in zip(ws, ws[1:]):
            if w1 and w2:
                a.append(w1[-1])
                b.append(w2[0])
                line_id.append(li)
    return a, b, np.array(line_id, dtype=int)


def break_pairs(lines, glyphs_of):
    a, b = [], []
    for l1, l2 in zip(lines, lines[1:]):
        w1 = [glyphs_of(w) for w in l1]
        w2 = [glyphs_of(w) for w in l2]
        w1 = [x for x in w1 if x]
        w2 = [x for x in w2 if x]
        if w1 and w2:
            a.append(w1[-1][-1])
            b.append(w2[0][0])
    return a, b


def edge_pairs(lines, glyphs_of):
    f, l, bucket = [], [], []
    for ln in lines:
        for w in ln:
            gs = glyphs_of(w)
            if len(gs) >= 3:
                f.append(gs[0])
                l.append(gs[-1])
                bucket.append(min(len(gs), 8))
    return f, l, np.array(bucket)


def suffix_class(w):
    for s in SUFFIXES:
        if w.endswith(s) and len(w) > len(s):
            return s
    return "other"


def position_nmi(lines):
    S, P = [], []
    for ln in lines:
        n = len(ln)
        if n < 5:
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
            S.append(suffix_class(w))
            P.append(pos)
    s_cats = sorted(set(S))
    p_cats = ["first", "second", "middle", "penult", "last"]
    si = {s: i for i, s in enumerate(s_cats)}
    pi = {p: i for i, p in enumerate(p_cats)}
    a = np.array([si[x] for x in S])
    b = np.array([pi[x] for x in P])
    joint = np.zeros((len(s_cats), len(p_cats)))
    np.add.at(joint, (a, b), 1)
    n = joint.sum()
    pa = joint.sum(1) / n
    pb = joint.sum(0) / n
    pj = joint / n
    nz = pj > 0
    mi = float((pj[nz] * np.log2(pj[nz] / (pa[:, None] * pb[None, :])[nz])).sum())
    hs, hp = entropy(joint.sum(1)), entropy(joint.sum(0))
    return {"NMI": mi / math.sqrt(hs * hp) if hs and hp else float("nan"),
            "MI": mi, "H_s": hs, "H_p": hp, "N_pos": len(S)}


def encode(seq):
    vocab = {}
    out = []
    for x in seq:
        if x not in vocab:
            vocab[x] = len(vocab)
        out.append(vocab[x])
    return np.array(out, dtype=int), len(vocab)


def compute(lines, glyph_kind, nperm=NPERM, seed=SEED):
    glyphs_of = split_glyphs if glyph_kind == "eva" else (lambda w: list(w))
    words = [w for ln in lines for w in ln]
    wc = {}
    for w in words:
        wc[w] = wc.get(w, 0) + 1
    n = len(words)
    V = len(wc)

    h1, h2 = char_entropies([glyphs_of(w) for w in words])
    hw = entropy(list(wc.values()))
    hw_mm = hw + (V - 1) / (2 * n * math.log(2)) if n else float("nan")

    res = {"h1": h1, "h2": h2, "H_word": hw, "H_word_mm": hw_mm,
           "V": V, "N": n, "zipf": zipf_slope(wc),
           "hapax_rate": sum(1 for c in wc.values() if c == 1) / V if V else float("nan"),
           "mean_len": float(np.mean([len(glyphs_of(w)) for w in words])) if words else float("nan")}

    a, b, lid = boundary_pairs(lines, glyphs_of)
    a, _ = encode(a)
    b, _ = encode(b)
    k = max(a.max() + 1 if len(a) else 1, b.max() + 1 if len(b) else 1)
    rng = np.random.default_rng(seed)
    obs = mi_pairs(a, b, k)
    null = np.empty(nperm)
    for i in range(nperm):
        null[i] = mi_pairs(a, within_group_shuffle(b, lid, rng), k)
    res["mi_within"] = {"Delta": obs - null.mean(), "obs": obs, "null_mean": float(null.mean()),
                        "p": float((1 + np.sum(null >= obs)) / (nperm + 1)), "n_pairs": int(len(a))}

    a2, b2 = break_pairs(lines, glyphs_of)
    a2, _ = encode(a2)
    b2, _ = encode(b2)
    k2 = max(a2.max() + 1 if len(a2) else 1, b2.max() + 1 if len(b2) else 1)
    if len(a2) >= 5:
        obs2 = mi_pairs(a2, b2, k2)
        null2 = np.empty(nperm)
        for i in range(nperm):
            null2[i] = mi_pairs(a2, rng.permutation(b2), k2)
        res["mi_break"] = {"Delta": obs2 - null2.mean(), "obs": obs2,
                           "null_mean": float(null2.mean()),
                           "p": float((1 + np.sum(null2 >= obs2)) / (nperm + 1)), "n_pairs": int(len(a2))}
    else:
        res["mi_break"] = {"Delta": float("nan"), "n_pairs": int(len(a2))}

    f, l, bk = edge_pairs(lines, glyphs_of)
    f, _ = encode(f)
    l, _ = encode(l)
    kk = max(f.max() + 1 if len(f) else 1, l.max() + 1 if len(l) else 1)
    if len(f) >= 10:
        obs3 = cmi_buckets(f, l, bk, kk)
        null3 = np.empty(nperm)
        for i in range(nperm):
            null3[i] = cmi_buckets(f, within_group_shuffle(l, bk, rng), bk, kk)
        res["edge"] = {"Delta": obs3 - null3.mean(), "obs": obs3, "null_mean": float(null3.mean()),
                       "p": float((1 + np.sum(null3 >= obs3)) / (nperm + 1)), "n_pairs": int(len(f))}
    else:
        res["edge"] = {"Delta": float("nan"), "n_pairs": int(len(f))}

    res["pos"] = position_nmi(lines)
    return res


def row10(r):
    return {"F1_h2": r["h2"], "F2_Hword": r["H_word_mm"], "F3_zipf": r["zipf"],
            "F4_mi_within": r["mi_within"]["Delta"], "F5_mi_break": r["mi_break"]["Delta"],
            "F6_edge": r["edge"]["Delta"], "F7_pos_nmi": r["pos"]["NMI"],
            "F8_hapax": r["hapax_rate"], "F9_h1": r["h1"], "F10_mean_len": r["mean_len"]}


def load_ivtff_lines(path):
    parsed = ivtff.parse_file(str(path), Path(path).name)
    lines = []
    for page in parsed["page_order"]:
        rec = parsed["pages"][page]
        for lineno in sorted(rec["lines"]):
            entry = rec["lines"][lineno]
            if not P_META.match(entry["meta"]):
                continue
            toks = []
            for x in entry["tokens"]:
                x = x.replace("'", "")
                if re.fullmatch(r"[a-z]+", x):
                    toks.append(x)
            if toks:
                lines.append(toks)
    return lines


def load_flat(path):
    lines = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            toks = [t for t in raw.split() if t]
            if toks:
                lines.append(toks)
    return lines
