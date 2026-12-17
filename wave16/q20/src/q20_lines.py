#!/usr/bin/env python3
"""Q20 / T2 - can lines of one folio be attributed to different hands?

Pre-registered in PRE-REGISTRATION.md. ZL lines with >= 4 cleaned tokens from
pages carrying a $H hand label. Nearest-neighbour tests with a page-level
permutation null, plus the within-folio f72r check.
"""
import os, sys, re, json, random
from collections import defaultdict, Counter
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ivtff import clean_text

DATA = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(20261216)
MIN_TOK = 4

def read_lines(path):
    meta, pages = {}, defaultdict(list)
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        mh = re.match(r"^<([^.>]+)>\s+<! \s*(.*)>\s*$", line)
        if mh:
            meta[mh.group(1)] = dict(re.findall(r"\$(\w+)=(\S+)", mh.group(2)))
            continue
        mt = re.match(r"^<([^>]+)>\s+(.*)$", line)
        if not mt:
            continue
        m2 = re.match(r"^([^.]+)\.(\d+),(\S*)$", mt.group(1))
        if not m2:
            continue
        toks = clean_text(mt.group(2))
        if len(toks) >= MIN_TOK:
            pages[m2.group(1)].append(toks)
    return meta, pages

def h2(toks):
    chars = "".join(toks)
    if len(chars) < 3:
        return 0.0
    bi = Counter(zip(chars, chars[1:]))
    uni = Counter(chars[:-1])
    K = len(set(chars))
    N = sum(bi.values())
    H = 0.0
    for (a, b), c in bi.items():
        p = (c + 0.5) / (uni[a] + 0.5 * K)
        H -= (c / N) * np.log2(p)
    return H

SUFFIXES = ["dy", "in", "ey", "ar", "al", "ol", "or", "aiin", "chy", "y"]

def feats(toks):
    n = len(toks)
    f = [h2(toks), float(np.mean([len(t) for t in toks])), len(set(toks)) / n]
    for s in SUFFIXES:
        f.append(sum(1 for t in toks if t.endswith(s)) / n)
    return f

def nn_edges(X, page_idx, restrict_lang=None):
    """For each line, index of nearest line from another page (optionally
    restricted to pages of the same language). Returns (edge_pairs, nn_pages)."""
    n = len(X)
    pairs = []
    for i in range(n):
        pi = page_idx[i]
        mask = page_idx != pi
        if restrict_lang is not None:
            li = restrict_lang[i]
            if li < 0:
                continue
            mask &= restrict_lang == li
        if not mask.any():
            continue
        d = ((X[mask] - X[i]) ** 2).sum(axis=1)
        j = np.where(mask)[0][int(np.argmin(d))]
        pairs.append((i, j))
    return pairs

def edge_rate(pairs, labels):
    if not pairs:
        return None
    s = sum(1 for i, j in pairs if labels[i] == labels[j])
    return s / len(pairs)

def main():
    meta, pages = read_lines(os.path.join(DATA, "ZL3b-n.txt"))
    page_list = [p for p in pages if p in meta and meta[p].get("H", "").isdigit()]
    page_list.sort()
    pidx = {p: k for k, p in enumerate(page_list)}
    page_hand = np.array([int(meta[p]["H"]) for p in page_list])
    page_lang = [meta[p].get("L", "") for p in page_list]

    page_of, hand_of, lang_of, X = [], [], [], []
    for p in page_list:
        for toks in pages[p]:
            page_of.append(pidx[p]); hand_of.append(int(meta[p]["H"]))
            lang_of.append(page_lang[pidx[p]])
            X.append(feats(toks))
    X = np.array(X, dtype=float)
    X = (X - X.mean(axis=0)) / np.where(X.std(axis=0) == 0, 1, X.std(axis=0))
    page_of = np.array(page_of); hand_of = np.array(hand_of)

    def lang_code(l):
        return 0 if l == "A" else (1 if l == "B" else -1)
    lang_of = np.array([lang_code(l) for l in lang_of])

    res = {"n_lines": int(len(X)), "n_pages": len(page_list),
           "hand_pages": {int(h): int((page_hand == h).sum()) for h in range(1, 6)},
           "hand_lines": {int(h): int((hand_of == h).sum()) for h in range(1, 6)}}

    # Page-level baseline: mean features, leave-one-page-out nearest centroid.
    PX = np.array([X[page_of == k].mean(axis=0) for k in range(len(page_list))])

    def loo_acc(labels):
        correct = 0
        for i in range(len(PX)):
            tr = np.arange(len(PX)) != i
            cent = {h: PX[tr][labels[tr] == h].mean(axis=0) for h in np.unique(labels[tr])}
            pred = min(cent, key=lambda h: ((PX[i] - cent[h]) ** 2).sum())
            correct += int(pred == labels[i])
        return correct / len(PX)

    obs_acc = loo_acc(page_hand)
    null_acc = []
    for _ in range(200):
        null_acc.append(loo_acc(RNG.permutation(page_hand)))
    null_acc.sort()
    res["page_level"] = {"obs_acc": obs_acc, "null_mean": float(np.mean(null_acc)),
                         "null_p95": null_acc[int(0.95 * 200)],
                         "p": (1 + sum(a >= obs_acc for a in null_acc)) / 201}

    # T2-A: line-level NN, null = hand labels permuted across pages.
    def perm_null(pairs, nperm=500):
        obs = edge_rate(pairs, hand_of)
        rates = []
        for _ in range(nperm):
            lab = page_hand[RNG.permutation(len(page_hand))][page_of]
            rates.append(edge_rate(pairs, lab))
        rates = np.array(rates)
        return {"obs": obs, "mean": float(rates.mean()),
                "p95": float(np.percentile(rates, 95)),
                "p": float((1 + (rates >= obs).sum()) / (nperm + 1))}

    for name, rl in (("all", None), ("same_language", lang_of)):
        pairs = nn_edges(X, page_of, rl)
        M = np.zeros((6, 6), dtype=int)
        for i, j in pairs:
            M[hand_of[i], hand_of[j]] += 1
        res["line_nn_" + name] = {"n_edges": len(pairs), "M": M.tolist(),
                                  "null": perm_null(pairs)}

    # T2-B: f72r as one folio group versus other hand-4 pages.
    folio = np.array([("F72R" if p.startswith("f72r") else p) for p in page_list])
    def group_foreign_rate(g):
        members = set(np.where(folio == g)[0])
        M = np.zeros((6, 6), dtype=int)
        for i in range(len(X)):
            if page_of[i] not in members:
                continue
            mask = ~np.isin(page_of, list(members))
            d = ((X[mask] - X[i]) ** 2).sum(axis=1)
            j = np.where(mask)[0][int(np.argmin(d))]
            M[hand_of[i], hand_of[j]] += 1
        tot = M.sum()
        return (float(M.sum() - np.trace(M)) / tot if tot else None, int(tot), M.tolist())
    fr, fn, fM = group_foreign_rate("F72R")
    others = []
    for g in sorted(set(folio)):
        if g == "F72R":
            continue
        k = int(np.where(folio == g)[0][0])
        if page_hand[k] != 4:
            continue
        v = group_foreign_rate(g)[0]
        if v is not None:
            others.append(v)
    others.sort()
    res["folio_f72r"] = {"n_lines": fn, "foreign_rate": fr, "M": fM,
                         "h4_others_n": len(others),
                         "h4_others_mean": float(np.mean(others)) if others else None,
                         "h4_others_p95": others[int(0.95 * len(others))] if others else None,
                         "h4_others_min": others[0] if others else None,
                         "h4_others_max": others[-1] if others else None}

    with open(os.path.join(OUT, "t2_lines.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()