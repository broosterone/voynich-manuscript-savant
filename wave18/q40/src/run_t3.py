"""T3 - frequency resemblance alone (Q40, pre-registered).

Aggregate statistics on ZL and on the two decoys D1 (final glyphs permuted
within rows) and D2 (glyphs permuted within words): final-glyph distribution,
word-length distribution, h2 and within-line MI. Shows that D1 matches the
aggregates exactly while T1 separates them.
"""
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus

ROOT = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
DATA = os.path.join(HERE, "..", "data")
SEED = 20261216


def final_dist(segs):
    c = Counter()
    for s in segs:
        for t in s["tokens"]:
            if t is not None:
                c[corpus.glyphs(t)[-1]] += 1
    return c


def len_dist(segs):
    c = Counter()
    for s in segs:
        for t in s["tokens"]:
            if t is not None:
                c[len(corpus.glyphs(t))] += 1
    return c


def tv(a, b):
    keys = set(a) | set(b)
    na, nb = sum(a.values()), sum(b.values())
    return 0.5 * sum(abs(a.get(k, 0) / na - b.get(k, 0) / nb) for k in keys)


def h2(segs):
    pair = Counter()
    prev = Counter()
    nxt = Counter()
    for s in segs:
        for t in s["tokens"]:
            if t is None:
                continue
            g = corpus.glyphs(t)
            for x, y in zip(g, g[1:]):
                pair[(x, y)] += 1
                prev[x] += 1
                nxt[y] += 1
    tot = sum(pair.values())
    H = 0.0
    for (x, y), c in pair.items():
        H -= (c / tot) * np.log2(c / prev[x])
    return float(H)


def mi_within(segs, nperm=199, seed=SEED):
    rng = np.random.default_rng(seed)
    pairs = []
    for s in segs:
        toks = [corpus.glyphs(t) for t in s["tokens"] if t is not None]
        for a, b in zip(toks, toks[1:]):
            pairs.append((a[-1], b[0]))
    def mi(ps):
        n = len(ps)
        ca = Counter(p[0] for p in ps)
        cb = Counter(p[1] for p in ps)
        cab = Counter(ps)
        v = 0.0
        for (a, b), c in cab.items():
            v += (c / n) * np.log2((c * n) / (ca[a] * cb[b]))
        return v
    obs = mi(pairs)
    bs = [p[1] for p in pairs]
    null = []
    for r in range(nperm):
        rng.shuffle(bs)
        null.append(mi([(p[0], b) for p, b in zip(pairs, bs)]))
    return float(obs - np.mean(null))


def main():
    zl = corpus.load_zl(ROOT)
    rng = np.random.default_rng(SEED + 503)
    d1 = []
    for s in zl:
        toks = list(s["tokens"])
        for a, b in s["rows"]:
            idx = [i for i in range(a, b) if toks[i] is not None]
            gl = [corpus.glyphs(toks[i]) for i in idx]
            fin = [g[-1] for g in gl]
            rng.shuffle(fin)
            for g, f in zip(gl, fin):
                g[-1] = f
            for i, g in zip(idx, gl):
                toks[i] = g      # glyph list, no re-parsing
        d1.append(dict(s, tokens=toks))
    rng2 = np.random.default_rng(SEED + 504)
    d2 = []
    for s in zl:
        toks = []
        for t in s["tokens"]:
            if t is None:
                toks.append(None)
            else:
                g = corpus.glyphs(t)
                rng2.shuffle(g)
                toks.append(g)
        d2.append(dict(s, tokens=toks))

    out = {}
    for name, segs in (("ZL", zl), ("D1", d1), ("D2", d2)):
        out[name] = {
            "final_dist": dict(final_dist(segs)),
            "len_dist": dict(len_dist(segs)),
            "h2": h2(segs),
            "mi_within": mi_within(segs),
        }
    out["tv_final_ZL_D1"] = tv(final_dist(zl), final_dist(d1))
    out["tv_final_ZL_D2"] = tv(final_dist(zl), final_dist(d2))
    out["tv_len_ZL_D1"] = tv(len_dist(zl), len_dist(d1))
    out["tv_len_ZL_D2"] = tv(len_dist(zl), len_dist(d2))
    print(json.dumps({k: v for k, v in out.items() if not k.endswith("_dist")},
                     indent=1))
    with open(os.path.join(DATA, "t3_aggregates.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
