#!/usr/bin/env python3
"""M1 boundary ligatures - does glyph-shape merging at word boundaries explain S_dep?

Pre-registered design: ../PRE-REGISTRATION.md (sha256 in data/prereg_hash.txt).
Nothing here is interpreted without the known-answer controls.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ivtff  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
SHARED = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
PROJ = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16"

MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")
BAD_CHARS = set("@?<>0123456789")
SEED = 20261217
N_PERM = 999


# ---------------------------------------------------------------- glyphs
def split_glyphs(word):
    out = []
    i = 0
    while i < len(word):
        for m in MULTI:
            if word.startswith(m, i):
                out.append(m)
                i += len(m)
                break
        else:
            out.append(word[i])
            i += 1
    return out


def valid_token(tok):
    return bool(tok) and not any(c in BAD_CHARS for c in tok)


def tokenize_words(words):
    out = []
    for w in words:
        w = w.strip()
        if not valid_token(w):
            continue
        g = split_glyphs(w.lower())
        if g:
            out.append(g)
    return out


def load_ivtff_lines(path, lowercase=True):
    lines = []
    for locus, toks in ivtff.parse_file(path, lowercase=lowercase):
        g = tokenize_words(toks)
        if g:
            lines.append(g)
    return lines


def load_text_lines(path):
    lines = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            g = tokenize_words(line.split())
            if g:
                lines.append(g)
    return lines


# ---------------------------------------------------------------- pair data
def dep_data(lines):
    a, b, g = [], [], []
    for li, words in enumerate(lines):
        for i in range(len(words) - 1):
            a.append(words[i][-1])
            b.append(words[i + 1][0])
            g.append(li)
    return a, b, np.asarray(g, dtype=np.int64)


def within_word_data(lines):
    a, b, g = [], [], []
    wid = 0
    for words in lines:
        for w in words:
            for i in range(len(w) - 1):
                a.append(w[i])
                b.append(w[i + 1])
                g.append(wid)
            wid += 1
    return a, b, np.asarray(g, dtype=np.int64)


def encode_pairs(xs, ys):
    vocab = {}
    xi = np.fromiter((vocab.setdefault(g, len(vocab)) for g in xs), dtype=np.int64, count=len(xs))
    yi = np.fromiter((vocab.setdefault(g, len(vocab)) for g in ys), dtype=np.int64, count=len(ys))
    return xi, yi, vocab


def cell_contrib(counts, n, outer):
    p = counts / n
    out = np.zeros_like(p)
    mask = p > 0
    out[mask] = p[mask] * np.log2(p[mask] / outer[mask])
    return out


def permute_within_groups(rng, groups, values, pos=None):
    if pos is None:
        pos = np.argsort(groups, kind="stable")
    order = np.argsort(groups + rng.random(len(values)), kind="stable")
    out = np.empty_like(values)
    out[pos] = values[order]
    return out


def build_masks(msets, vocab, k):
    masks = {}
    for name, cells in msets.items():
        m = np.zeros((k, k), dtype=bool)
        for (ga, gb) in cells:
            if ga in vocab and gb in vocab:
                m[vocab[ga], vocab[gb]] = True
        masks[name] = m
    return masks


def analyze_pairs(x, y, groups, msets, vocab, seed=SEED, n_perm=N_PERM, keep_cells=False):
    """Delta = I_obs - mean(I_perm); per-cell decomposition; per-M-set delta and null."""
    rng = np.random.default_rng(seed)
    k = int(max(x.max(), y.max())) + 1
    n = len(x)
    counts = np.bincount(x * k + y, minlength=k * k).reshape(k, k).astype(np.float64)
    p = counts / n
    outer = np.outer(p.sum(1), p.sum(0))
    contrib = cell_contrib(counts, n, outer)
    i_obs = float(contrib.sum())

    masks = build_masks(msets, vocab, k)
    pos = np.argsort(groups, kind="stable")
    null_mi = np.empty(n_perm)
    null_cell = np.zeros((k, k))
    set_perm = {name: np.empty(n_perm) for name in msets}
    for r in range(n_perm):
        yp = permute_within_groups(rng, groups, y, pos)
        cp = np.bincount(x * k + yp, minlength=k * k).reshape(k, k).astype(np.float64)
        cc = cell_contrib(cp, n, outer)
        null_mi[r] = cc.sum()
        null_cell += cc
        for name in msets:
            set_perm[name][r] = cc[masks[name]].sum()
    null_cell /= n_perm
    delta_cell = contrib - null_cell
    delta = i_obs - float(null_mi.mean())
    abs_sum = float(np.abs(delta_cell).sum())

    res = {"n": int(n), "k": int(k), "i_obs": i_obs, "null_mean": float(null_mi.mean()),
           "null_sd": float(null_mi.std(ddof=1)), "delta": float(delta),
           "delta_over_sd": float(delta / (null_mi.std(ddof=1) + 1e-12)), "sets": {}}
    for name in msets:
        d_obs = float(delta_cell[masks[name]].sum())
        d_null = set_perm[name] - set_perm[name].mean()
        res["sets"][name] = {
            "delta_set": d_obs,
            "share": float(d_obs / delta) if abs(delta) > 1e-9 else None,
            "mass": float(p[masks[name]].sum()),
            "cells": int(masks[name].sum()),
            "p_perm": (1.0 + float(np.sum(np.abs(d_null) >= abs(d_obs)))) / (n_perm + 1.0),
            "null_sd": float(d_null.std(ddof=1)),
            "delta_abs_share": float(np.abs(delta_cell[masks[name]]).sum() / abs_sum) if abs_sum > 0 else None,
        }
    if keep_cells:
        res["_cells"] = {"counts": counts, "delta_cell": delta_cell, "contrib": contrib,
                         "null_cell": null_cell, "outer": outer, "masks": masks}
    return res


def subset_delta(x, y, groups, keep_mask, inv, seed=SEED, n_perm=N_PERM, global_null=False):
    x2 = np.array([x[i] for i in np.flatnonzero(keep_mask)], dtype=np.int64)
    y2 = np.array([y[i] for i in np.flatnonzero(keep_mask)], dtype=np.int64)
    g2 = groups[keep_mask]
    if global_null:
        g2 = np.zeros_like(g2)
    x2, y2, _ = encode_pairs([inv[v] for v in x2], [inv[v] for v in y2])
    rng = np.random.default_rng(seed)
    k = int(max(x2.max(), y2.max())) + 1
    n = len(x2)
    counts = np.bincount(x2 * k + y2, minlength=k * k).reshape(k, k).astype(np.float64)
    p = counts / n
    outer = np.outer(p.sum(1), p.sum(0))
    i_obs = float(cell_contrib(counts, n, outer).sum())
    pos = np.argsort(g2, kind="stable")
    null = np.empty(n_perm)
    for r in range(n_perm):
        yp = permute_within_groups(rng, g2, y2, pos)
        cp = np.bincount(x2 * k + yp, minlength=k * k).reshape(k, k).astype(np.float64)
        null[r] = cell_contrib(cp, n, outer).sum()
    return {"n": int(n), "i_obs": i_obs, "null_mean": float(null.mean()),
            "delta": float(i_obs - null.mean()), "null_sd": float(null.std(ddof=1))}


# ---------------------------------------------------------------- M sets
FAMILIES = [{"o", "a", "e", "d", "q", "p", "g"}, {"n", "m", "r", "s"},
            {"i", "y", "l", "t", "k", "f", "h"}, {"c", "ch", "sh"}]


def family_next():
    out = {}
    for fam in FAMILIES:
        f = sorted(fam)
        for i, g in enumerate(f):
            out[g] = f[(i + 1) % len(f)]
    return out


def m_sets(vocab):
    fams = FAMILIES
    m1 = {(g, g) for g in vocab}
    m2 = set(m1) | {("y", "i"), ("i", "y"), ("m", "n"), ("n", "m")}
    m3 = set(m1)
    for fam in fams:
        for a in fam:
            for b in fam:
                m3.add((a, b))
    return {"M1": m1, "M2": m2, "M3": m3, "S": m2 - m1}


def l_sets(vocab):
    m1 = {(g, g) for g in vocab}
    l2 = set(m1) | {("i", "j"), ("j", "i"), ("u", "v"), ("v", "u"), ("m", "n"), ("n", "m"),
                    ("c", "e"), ("e", "c"), ("i", "r"), ("r", "i"), ("i", "l"), ("l", "i")}
    l3 = set(m1)
    for fam in [{"i", "j", "l", "r", "t", "n", "m", "u", "v"}, {"c", "e", "o", "a"}]:
        for a in fam:
            for b in fam:
                l3.add((a, b))
    return {"L1": m1, "L2": l2, "L3": l3, "S": l2 - m1}


MERGE = {("y", "i"): "y", ("i", "y"): "y", ("m", "n"): "m", ("n", "m"): "m"}


def merge_target(a, b):
    if a == b:
        return a
    return MERGE.get((a, b), a)


# ---------------------------------------------------------------- controls
def synth_lines(lines, kind, lam, msets, kernel, seed=SEED):
    rng = np.random.default_rng(seed)
    out = []
    for words in lines:
        w2 = [list(w) for w in words]
        for i in range(len(w2) - 1):
            a = w2[i][-1]
            b = w2[i + 1][0]
            if rng.random() >= lam:
                continue
            if kind == "sandhi_copy":
                if (a, b) in msets["M2"]:
                    w2[i + 1][0] = a
            elif kind == "sandhi_merge":
                if (a, b) in msets["M2"]:
                    w2[i + 1][0] = merge_target(a, b)
            elif kind == "copy_all":
                w2[i + 1][0] = a
            elif kind == "family":
                if (a, b) in msets["M3"] - msets["M1"]:
                    w2[i + 1][0] = kernel.get(a, a)
            elif kind == "S_resolve":
                if (a, b) in msets["S"]:
                    w2[i + 1][0] = a
            elif kind == "kernel":
                w2[i + 1][0] = kernel.get(a, a)
        out.append(w2)
    return out


def quick_delta(x, y, groups, seed=SEED, n_perm=49):
    rng = np.random.default_rng(seed)
    k = int(max(x.max(), y.max())) + 1
    n = len(x)
    counts = np.bincount(x * k + y, minlength=k * k).reshape(k, k).astype(np.float64)
    p = counts / n
    outer = np.outer(p.sum(1), p.sum(0))
    i_obs = float(cell_contrib(counts, n, outer).sum())
    pos = np.argsort(groups, kind="stable")
    null = np.empty(n_perm)
    for r in range(n_perm):
        yp = permute_within_groups(rng, groups, y, pos)
        cp = np.bincount(x * k + yp, minlength=k * k).reshape(k, k).astype(np.float64)
        null[r] = cell_contrib(cp, n, outer).sum()
    return float(i_obs - null.mean())


def calibrate(lines, kind, msets, kernel, seed=SEED):
    best = None
    for lam in (0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0):
        lines2 = synth_lines(lines, kind, lam, msets, kernel, seed=seed)
        a2, b2, g = dep_data(lines2)
        x, y, _ = encode_pairs(a2, b2)
        d = quick_delta(x, y, g, seed=seed, n_perm=49)
        if best is None or abs(d - 0.15) < abs(best[1] - 0.15):
            best = (lam, d)
    return best


def shuffled_lines(lines, seed):
    """Dependency-free base: shuffle the boundary B glyphs within each line."""
    rng = np.random.default_rng(seed)
    out = []
    for words in lines:
        w2 = [list(w) for w in words]
        slots = [i + 1 for i in range(len(w2) - 1)]
        vals = [w2[i][0] for i in slots]
        rng.shuffle(vals)
        for i, v in zip(slots, vals):
            w2[i][0] = v
        out.append(w2)
    return out


def merge_transform(lines, target, model):
    """Apply a merging outcome to every boundary in target (lambda = 1)."""
    out = []
    for words in lines:
        w2 = [list(w) for w in words]
        drop = [False] * len(w2)
        for i in range(len(w2) - 1):
            if drop[i] or drop[i + 1]:
                continue
            a = w2[i][-1]
            b = w2[i + 1][0]
            if (a, b) not in target:
                continue
            if model == "copy":
                w2[i + 1][0] = a
            elif model == "resolve":
                w2[i + 1][0] = merge_target(a, b)
            elif model == "shift":
                w2[i + 1][0] = "\u00a7"
            elif model == "delete":
                if len(w2[i + 1]) == 1:
                    drop[i + 1] = True
                else:
                    w2[i + 1] = w2[i + 1][1:]
        out.append([w for w, d in zip(w2, drop) if not d])
    return out


# ---------------------------------------------------------------- main
def main():
    results = {}
    zl_lines = load_ivtff_lines(os.path.join(SHARED, "ZL3b-n.txt"))
    it_lines = load_ivtff_lines(os.path.join(SHARED, "IT2a-n.txt"))
    la_lines = load_text_lines(os.path.join(DATA, "latin_pg218.txt"))

    # ---- K2 parser agreement with b1
    k2 = {}
    for name, src, refname in (("ZL", "ZL3b-n.txt", "tokens_zl.jsonl"),
                              ("IT", "IT2a-n.txt", "tokens_it.jsonl")):
        ref = {}
        with open(os.path.join(PROJ, "wave1", "b1-corpus", "data", refname), encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                ref[rec["locus"]] = rec["tokens"]
        mine = {locus: toks for locus, toks in ivtff.parse_file(os.path.join(SHARED, src), lowercase=True)}
        mism = [k for k in ref if k in mine and ref[k] != mine[k]]
        k2[name] = {"loci_ref": len(ref), "loci_mine": len(mine),
                    "common": len(set(ref) & set(mine)), "mismatches": len(mism),
                    "first_mismatch": mism[:3]}
    results["K2_parser_agreement"] = k2

    # ---- main analysis per corpus
    for name, lines, ms_fn in (("ZL", zl_lines, m_sets), ("IT", it_lines, m_sets),
                               ("LATIN", la_lines, l_sets)):
        a, b, g = dep_data(lines)
        x, y, vocab = encode_pairs(a, b)
        inv = {v: k for k, v in vocab.items()}
        msets = ms_fn(vocab)
        r = analyze_pairs(x, y, g, msets, vocab, keep_cells=True)
        cells = r.pop("_cells")
        primary = "M2" if "M2" in msets else "L2"
        broad = "M3" if "M3" in msets else "L3"
        order = np.argsort(cells["delta_cell"], axis=None)[::-1]
        top = []
        tot_pos = float(np.sum(np.clip(cells["delta_cell"], 0, None)))
        cum = 0.0
        for idx in order[:15]:
            ia, ib = np.unravel_index(idx, cells["delta_cell"].shape)
            d = float(cells["delta_cell"][ia, ib])
            if d <= 0:
                break
            cum += d
            top.append({"a": inv[int(ia)], "b": inv[int(ib)],
                        "count": int(cells["counts"][ia, ib]),
                        "expected": float(cells["outer"][ia, ib] * r["n"]),
                        "delta": d, "cum_share_pos": cum / tot_pos if tot_pos > 0 else None,
                        "in_primary": bool(cells["masks"][primary][ia, ib]),
                        "in_broad": bool(cells["masks"][broad][ia, ib])})
        r["top_pairs"] = top
        pos_sorted = np.sort(np.clip(cells["delta_cell"], 0, None).ravel())[::-1]
        cumarr = np.cumsum(pos_sorted) / tot_pos
        r["n_pairs_50"] = int(np.searchsorted(cumarr, 0.5) + 1)
        r["n_pairs_80"] = int(np.searchsorted(cumarr, 0.8) + 1)
        r["n_cells_nonzero"] = int(np.sum(cells["counts"] > 0))
        m2mask = cells["masks"][primary]
        flat = x * r["k"] + y
        keep = m2mask.ravel()[flat]
        r["subtable_primary"] = subset_delta(x, y, g, keep, inv)
        r["subtable_nonprimary"] = subset_delta(x, y, g, ~keep, inv)
        r["subtable_primary_global"] = subset_delta(x, y, g, keep, inv, global_null=True)
        r["subtable_nonprimary_global"] = subset_delta(x, y, g, ~keep, inv, global_null=True)
        rows = []
        setnames = list(msets)
        for ia in range(r["k"]):
            for ib in range(r["k"]):
                if cells["counts"][ia, ib] > 0:
                    rows.append((inv[ia], inv[ib], int(cells["counts"][ia, ib]),
                                 cells["outer"][ia, ib] * r["n"],
                                 float(cells["delta_cell"][ia, ib]),
                                 int(cells["masks"][setnames[0]][ia, ib]),
                                 int(cells["masks"][setnames[1]][ia, ib]),
                                 int(cells["masks"][setnames[2]][ia, ib])))
        rows.sort(key=lambda t: -t[4])
        with open(os.path.join(DATA, "pairs_" + name + ".csv"), "w", encoding="utf-8") as f:
            f.write("a,b,count,expected,delta,M1,M2,M3\n")
            for t in rows:
                f.write("%s,%s,%d,%.4f,%.6f,%d,%d,%d\n" % t)
        pa = cells["counts"].sum(1) / r["n"]
        pb = cells["counts"].sum(0) / r["n"]
        r["final_glyphs"] = {inv[i]: float(pa[i]) for i in np.argsort(pa)[::-1] if pa[i] > 0}
        r["initial_glyphs"] = {inv[i]: float(pb[i]) for i in np.argsort(pb)[::-1] if pb[i] > 0}
        results[name] = r

    # ---- within-word control on ZL (grouping by word)
    a, b, g2 = within_word_data(zl_lines)
    x, y, vocab = encode_pairs(a, b)
    results["WITHIN_WORD_ZL"] = analyze_pairs(x, y, g2, m_sets(vocab), vocab, n_perm=199)

    # ---- synthetic controls, on a dependency-free base (Amendment 2)
    a, b, g = dep_data(zl_lines)
    x, y, vocab = encode_pairs(a, b)
    msets = m_sets(vocab)
    base_lines = shuffled_lines(zl_lines, seed=SEED + 2)
    ab, bb, gb = dep_data(base_lines)
    xb, yb, _ = encode_pairs(ab, bb)
    controls = {"base_shuffled": {"delta_pilot": quick_delta(xb, yb, gb, n_perm=199)}}
    rng = np.random.default_rng(4242)
    glyphs = sorted(vocab)
    perm = list(glyphs)
    rng.shuffle(perm)
    kernel = dict(zip(glyphs, perm))
    fnext = family_next()
    for kind, kmer in (("family", fnext), ("copy_all", kernel), ("kernel", kernel),
                       ("S_resolve", kernel)):
        lam, pilot = calibrate(base_lines, kind, msets, kmer)
        lines2 = synth_lines(base_lines, kind, lam, msets, kmer)
        a2, b2, g2 = dep_data(lines2)
        x2, y2, v2 = encode_pairs(a2, b2)
        r = analyze_pairs(x2, y2, g2, msets, v2, n_perm=299)
        controls[kind] = {"lambda": lam, "pilot_delta": pilot,
                          **{k: r[k] for k in ("n", "delta", "sets")}}
    # K5 negative: pure within-line shuffle of B
    yp = permute_within_groups(np.random.default_rng(SEED + 1), g, y)
    r = analyze_pairs(x, yp, g, msets, vocab, n_perm=299)
    controls["shuffle_null"] = {k: r[k] for k in ("n", "delta", "sets")}
    # ---- maximal-merge upper bound (Amendment 2)
    bound = {}
    for setname in ("M2", "M3"):
        for model in ("copy", "resolve", "shift", "delete"):
            lines2 = merge_transform(base_lines, msets[setname], model)
            a2, b2, g2 = dep_data(lines2)
            x2, y2, v2 = encode_pairs(a2, b2)
            r = analyze_pairs(x2, y2, g2, msets, v2, n_perm=199)
            bound[setname + "_" + model] = {
                "n": r["n"], "delta": r["delta"],
                "share_M2": r["sets"]["M2"]["share"],
                "delta_S": r["sets"]["S"]["delta_set"]}
    controls["max_merge_bound"] = bound
    results["CONTROLS"] = controls

    with open(os.path.join(DATA, "results.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1, sort_keys=True, default=float)
    print(json.dumps({k: (v if k == "K2_parser_agreement" else
                         {kk: v[kk] for kk in ("n", "delta", "delta_over_sd", "sets")
                          if kk in v})
                      for k, v in results.items() if k != "CONTROLS"}, indent=1, default=float))
    print(json.dumps(results["CONTROLS"], indent=1, default=float))


if __name__ == "__main__":
    main()
