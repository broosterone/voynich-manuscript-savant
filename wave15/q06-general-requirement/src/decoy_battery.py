#!/usr/bin/env python3
"""Q06 decoy battery.

Builds a ladder of decoys that preserve increasing amounts of connection
structure of the ZL / IT text and measures a panel of text statistics on each.

Levels
  REAL   the corpus as loaded
  D0     UNI    global token shuffle, re-sliced into the original line lengths
  D1     LINE   within-line token shuffle
  D2     WBIG   within-line Eulerian trail of the word bigram multigraph
                (first and last word of each line fixed)
  D3     GRELAB random bijection of the glyph alphabet
  D4     GBIG   swaps of glyphs with identical predecessor and successor
                (within-word bigram multiset preserved exactly)
  D5     XCHG   exchanges of same-length words with identical first and last
                glyph, within line, outside the first and last slot
                (the f70v1.12 move generalized)

Statistics: S_dep, F4, F7b, h2, MIw, LFP, TTR (definitions in PRE-REGISTRATION.md).

Usage: python3 src/decoy_battery.py --out data/decoy_results.json [--corpus ZL]
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file  # noqa: E402

CLEAN_RE = re.compile(r"^[a-z]{1,20}$")
SEED = 20261216
DRAWS_F4 = 499
TARGET_TOKENS = 20000
DATA = Path("/home/User/.openclaw/workspace/tmp/voynich-2026-12-16")  # placeholder, fixed below
DATA = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")


# ----------------------------------------------------------------- loading
def is_prose(meta):
    return len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"


def load_lines(path, target=TARGET_TOKENS):
    parsed = parse_file(str(path), "X")
    lines, n = [], 0
    for page in parsed["page_order"]:
        for lineno in sorted(parsed["pages"][page]["lines"]):
            rec = parsed["pages"][page]["lines"][lineno]
            if not is_prose(rec["meta"]):
                continue
            toks = [t.lower() for t in rec["tokens"]]
            toks = [t for t in toks if CLEAN_RE.match(t)]
            if toks:
                lines.append(toks)
                n += len(toks)
            if n >= target:
                return lines
    return lines


# ------------------------------------------------------------- statistics
def entropy(ids):
    if len(ids) == 0:
        return 0.0
    c = np.bincount(ids.astype(np.int64))
    p = c[c > 0] / c.sum()
    return float(-(p * np.log2(p)).sum())


def mi_bits(x, y):
    if len(x) == 0:
        return 0.0
    nx = int(x.max()) + 1
    ny = int(y.max()) + 1
    tab = np.bincount(x.astype(np.int64) * ny + y, minlength=nx * ny).reshape(nx, ny)
    p = tab / tab.sum()
    px = p.sum(axis=1, keepdims=True)
    py = p.sum(axis=0, keepdims=True)
    nz = p > 0
    return float((p[nz] * np.log2(p[nz] / (px * py)[nz])).sum())


def cond_entropy(x, y):
    """H(y | x) from paired integers."""
    if len(x) == 0:
        return 0.0
    nx = int(x.max()) + 1
    ny = int(y.max()) + 1
    tab = np.bincount(x.astype(np.int64) * ny + y, minlength=nx * ny).reshape(nx, ny)
    p = tab / tab.sum()
    joint = p[p > 0]
    h_xy = float(-(joint * np.log2(joint)).sum())
    return h_xy - entropy(x)


def gmap_of(lines):
    glyphs = sorted({g for line in lines for w in line for g in w})
    return {g: i for i, g in enumerate(glyphs)}


def boundary_arrays(lines, gmap):
    F, L, lid = [], [], []
    for k, line in enumerate(lines):
        for w in line:
            F.append(gmap[w[0]])
            L.append(gmap[w[-1]])
            lid.append(k)
    return (np.array(F, dtype=np.int64), np.array(L, dtype=np.int64),
            np.array(lid, dtype=np.int64))


def s_dep(lines, gmap):
    F, L, lid = boundary_arrays(lines, gmap)
    m = lid[:-1] == lid[1:]
    return mi_bits(L[:-1][m], F[1:][m])


def f4_stat(lines, gmap, rng, draws=DRAWS_F4):
    F, L, lid = boundary_arrays(lines, gmap)
    m = lid[:-1] == lid[1:]
    obs = mi_bits(L[:-1][m], F[1:][m])
    N = len(F)
    null = []
    chunk = 50
    done = 0
    while done < draws:
        d = min(chunk, draws - done)
        keys = rng.random((d, N)) + lid[None, :]
        P = np.argsort(keys, axis=1)
        for r in range(d):
            pp = P[r]
            mm = lid[pp][:-1] == lid[pp][1:]
            null.append(mi_bits(L[pp][:-1][mm], F[pp][1:][mm]))
        done += d
    null = np.array(null)
    return obs - float(null.mean()), float(null.std(ddof=1) / np.sqrt(len(null)))


def f7b(lines, gmap):
    S, P = [], []
    for line in lines:
        n = len(line)
        if n < 2:
            continue
        for i, w in enumerate(line):
            S.append(gmap[w[-1]])
            P.append(0 if i == 0 else (1 if i == n - 1 else 2))
    S = np.array(S, dtype=np.int64)
    P = np.array(P, dtype=np.int64)
    hs, hp = entropy(S), entropy(P)
    if hs * hp <= 0:
        return 0.0
    return mi_bits(S, P) / np.sqrt(hs * hp)


def h2(lines, gmap):
    xs, ys = [], []
    for line in lines:
        for w in line:
            for a, b in zip(w, w[1:]):
                xs.append(gmap[a])
                ys.append(gmap[b])
    return cond_entropy(np.array(xs, dtype=np.int64), np.array(ys, dtype=np.int64))


def miw(lines):
    vocab = {}
    xs, ys = [], []
    for line in lines:
        ids = [vocab.setdefault(w, len(vocab)) for w in line]
        for a, b in zip(ids, ids[1:]):
            xs.append(a)
            ys.append(b)
    return mi_bits(np.array(xs, dtype=np.int64), np.array(ys, dtype=np.int64))


def lfp(lines):
    d = [len(line[-1]) - np.mean([len(w) for w in line[:-1]])
         for line in lines if len(line) >= 2]
    return float(np.mean(d)) if d else 0.0


def ttr(lines):
    toks = [w for line in lines for w in line]
    return len(set(toks)) / len(toks) if toks else 0.0


def all_stats(lines, gmap, rng):
    f4, f4_se = f4_stat(lines, gmap, rng)
    return {
        "S_dep": s_dep(lines, gmap),
        "F4": f4,
        "F4_mc_se": f4_se,
        "F7b": f7b(lines, gmap),
        "h2": h2(lines, gmap),
        "MIw": miw(lines),
        "LFP": lfp(lines),
        "TTR": ttr(lines),
    }


# ----------------------------------------------------------------- decoys
def d0_uni(lines, rng):
    toks = [w for line in lines for w in line]
    rng.shuffle(toks)
    out, i = [], 0
    for line in lines:
        out.append(toks[i:i + len(line)])
        i += len(line)
    return out


def d1_line(lines, rng):
    return [list(rng.permutation(line)) for line in lines]


def euler_trail(words, rng):
    n = len(words)
    if n <= 2:
        return list(words)
    adj = defaultdict(list)
    for a, b in zip(words, words[1:]):
        adj[a].append(b)
    for k in adj:
        rng.shuffle(adj[k])
    stack = [words[0]]
    path = []
    while stack:
        v = stack[-1]
        if adj[v]:
            stack.append(adj[v].pop())
        else:
            path.append(stack.pop())
    path.reverse()
    return path


def d2_wbig(lines, rng):
    return [euler_trail(line, rng) for line in lines]


def d3_grelab(lines, rng):
    glyphs = sorted({g for line in lines for w in line for g in w})
    perm = list(rng.permutation(len(glyphs)))
    mp = {g: glyphs[p] for g, p in zip(glyphs, perm)}
    return [[("".join(mp[g] for g in w)) for w in line] for line in lines]


def d4_gbig(lines, rng, n_swaps=20000):
    flat = [list(w) for line in lines for w in line]
    buckets = defaultdict(list)
    for wi, w in enumerate(flat):
        n = len(w)
        for p in range(n):
            pred = w[p - 1] if p > 0 else "^"
            succ = w[p + 1] if p < n - 1 else "$"
            buckets[(pred, succ)].append((wi, p))
    keys = [k for k, v in buckets.items() if len(v) > 1]
    if not keys:
        return [[("".join(w)) for w in line] for line in lines]
    for _ in range(n_swaps):
        k = keys[rng.integers(len(keys))]
        b = buckets[k]
        i, j = rng.integers(len(b)), rng.integers(len(b))
        if i == j:
            continue
        (wi, pi), (wj, pj) = b[i], b[j]
        if wi == wj and abs(pi - pj) <= 1:
            continue  # overlapping bigrams would not be preserved
        # keys were built before earlier swaps: re-check the current context
        pre_i = flat[wi][pi - 1] if pi > 0 else "^"
        suc_i = flat[wi][pi + 1] if pi < len(flat[wi]) - 1 else "$"
        pre_j = flat[wj][pj - 1] if pj > 0 else "^"
        suc_j = flat[wj][pj + 1] if pj < len(flat[wj]) - 1 else "$"
        if (pre_i, suc_i) != (pre_j, suc_j):
            continue
        flat[wi][pi], flat[wj][pj] = flat[wj][pj], flat[wi][pi]
    out, i = [], 0
    for line in lines:
        out.append(["".join(w) for w in flat[i:i + len(line)]])
        i += len(line)
    return out


def d5_xchg(lines, rng, max_exchanges=400):
    out = [list(line) for line in lines]
    pairs = 0
    exchanges = 0
    for line in out:
        n = len(line)
        if n <= 2:
            continue
        groups = defaultdict(list)
        for i in range(1, n - 1):
            w = line[i]
            groups[(len(w), w[0], w[-1])].append(i)
        for k, idxs in groups.items():
            pairs += len(idxs) * (len(idxs) - 1) // 2
            rng.shuffle(idxs)
            for a, b in zip(idxs[0::2], idxs[1::2]):
                if line[a] != line[b] and exchanges < max_exchanges:
                    line[a], line[b] = line[b], line[a]
                    exchanges += 1
    return out, pairs, exchanges


# ------------------------------------------------------------------ main
def run_corpus(name, path, reps):
    rng = np.random.default_rng(SEED)
    lines = load_lines(path)
    gm = gmap_of(lines)
    records = []
    base = all_stats(lines, gm, rng)
    records.append({"corpus": name, "level": "REAL", "rep": 0,
                    "tokens": sum(len(l) for l in lines), "lines": len(lines), **base})
    levels = {
        "D0_UNI": lambda: d0_uni(lines, rng),
        "D1_LINE": lambda: d1_line(lines, rng),
        "D2_WBIG": lambda: d2_wbig(lines, rng),
        "D3_GRELAB": lambda: d3_grelab(lines, rng),
        "D4_GBIG": lambda: d4_gbig(lines, rng),
        "D5_XCHG": lambda: d5_xchg(lines, rng)[0],
    }
    for level, fn in levels.items():
        for rep in range(1, reps + 1):
            dec = fn()
            gm2 = gmap_of(dec) if level == "D3_GRELAB" else gm
            st = all_stats(dec, gm2, rng)
            records.append({"corpus": name, "level": level, "rep": rep,
                            "tokens": sum(len(l) for l in dec), "lines": len(dec), **st})
            print(f"{name} {level} {rep}/{reps} S_dep={st['S_dep']:.6f} h2={st['h2']:.6f}",
                  flush=True)
    return records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/decoy_results.json")
    ap.add_argument("--corpus", default="ZL,IT")
    ap.add_argument("--reps", type=int, default=20)
    args = ap.parse_args()
    corpora = {"ZL": DATA / "ZL3b-n.txt", "IT": DATA / "IT2a-n.txt"}
    records = []
    for name in args.corpus.split(","):
        records += run_corpus(name, corpora[name], args.reps)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(records, fh, indent=1)
    print("wrote", args.out, len(records), "records")


if __name__ == "__main__":
    main()
