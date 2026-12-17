#!/usr/bin/env python3
"""T4: catalog of maximal exact repeated token sequences (>= 8 tokens) in a transcription.

A pair (i, j), i < j, is reported with its maximal extension L. Occurrences must not
overlap (j - i >= L). The scan is run on the real text and on shuffled controls
(token order shuffled within each line, line lengths preserved).
"""
import json, random, sys
from collections import Counter
from parse_ivtff import parse
from extract_quires import folio_num
from quire_map import quire_of_folio

MINLEN = 8

def flatten(pages, order):
    toks, page_of, line_of = [], [], []
    for p in order:
        for li, line in enumerate(pages[p]):
            for t in line:
                toks.append(t); page_of.append(p); line_of.append(li)
    return toks, page_of, line_of

def maximal_repeats(toks, minlen=MINLEN, max_pairs=400000):
    pos = {}
    for i in range(len(toks) - minlen + 1):
        key = tuple(toks[i:i+minlen])
        pos.setdefault(key, []).append(i)
    pairs = {}
    n = 0
    for key, ps in pos.items():
        if len(ps) < 2:
            continue
        for a in range(len(ps)):
            for b in range(a+1, len(ps)):
                i, j = ps[a], ps[b]
                if j - i < minlen:
                    continue
                l = 0
                while i-l-1 >= 0 and j-l-1 >= 0 and toks[i-l-1] == toks[j-l-1]:
                    l += 1
                r = minlen
                while j+r < len(toks) and toks[i+r] == toks[j+r]:
                    r += 1
                s, t = i-l, j-l
                L = l + r
                if t - s < L:  # occurrences overlap after extension
                    continue
                k = (s, t)
                if pairs.get(k, 0) < L:
                    pairs[k] = L
                n += 1
                if n > max_pairs:
                    return pairs
    return pairs

def classify(pairs, page_of, line_of, toks_len):
    rows = []
    quire_of_tok = [quire_of_folio(folio_num(p)) for p in page_of]
    for (i, j), L in sorted(pairs.items(), key=lambda kv: -kv[1]):
        pi, pj = page_of[i], page_of[j]
        qi, qj = quire_of_tok[i], quire_of_tok[j]
        if pi == pj and line_of[i] == line_of[j]:
            cls = "same-line"
        elif pi == pj:
            cls = "same-page"
        elif qi == qj:
            cls = "same-quire"
        else:
            cls = "cross-quire"
        rows.append(dict(i=i, j=j, L=L, page_i=pi, page_j=pj, line_i=line_of[i],
                         line_j=line_of[j], quire_i=qi, quire_j=qj,
                         distance=j - i, cls=cls))
    return rows

def reclame_config(rows, pages, order, K=10):
    """Repeat pair in catchword configuration: one occurrence ends within K tokens
    of a quire end, the other starts within K tokens of the next quire start."""
    from quire_map import BOUNDARIES
    # token index ranges per quire
    ranges = {}
    start = 0
    idx = 0
    for p in order:
        n = sum(len(l) for l in pages[p])
        q = quire_of_folio(folio_num(p))
        if q not in ranges:
            ranges[q] = [idx, idx + n - 1]
        else:
            ranges[q][1] = idx + n - 1
        idx += n
    hits = []
    for r in rows:
        for q, end, nxt, bridge in BOUNDARIES:
            if not bridge or not nxt or q not in ranges or q + 1 not in ranges:
                continue
            lo, hi = ranges[q]
            lo2, hi2 = ranges[q + 1]
            def near_end(x): return lo <= x <= hi and x >= hi - K + 1
            def near_start(x): return lo2 <= x <= hi2 and x <= lo2 + K - 1
            if (near_end(r["i"]) and near_start(r["j"])) or (near_end(r["j"]) and near_start(r["i"])):
                hits.append(dict(r, boundary=f"{q}->{q+1}"))
    return hits

def summarize(pairs):
    lens = Counter()
    for L in pairs.values():
        if L < 10: lens["8-9"] += 1
        elif L < 13: lens["10-12"] += 1
        elif L < 20: lens["13-19"] += 1
        elif L < 50: lens["20-49"] += 1
        else: lens["50+"] += 1
    return dict(n=len(pairs), max_len=max(pairs.values()) if pairs else 0,
                hist=dict(lens))

if __name__ == "__main__":
    path = sys.argv[1]
    label = sys.argv[2] if len(sys.argv) > 2 else "zl"
    nshuf = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    pages, order = parse(path)
    toks, page_of, line_of = flatten(pages, order)
    pairs = maximal_repeats(toks)
    rows = classify(pairs, page_of, line_of, len(toks))
    rec = reclame_config(rows, pages, order)
    real = summarize(pairs)

    rng = random.Random(20261216)
    shuf_stats = []
    for s in range(nshuf):
        stoks = []
        for p in order:
            for line in pages[p]:
                l = line[:]
                rng.shuffle(l)
                stoks.extend(l)
        sp = maximal_repeats(stoks)
        shuf_stats.append(summarize(sp))
    maxs = sorted(x["max_len"] for x in shuf_stats)
    counts = sorted(x["n"] for x in shuf_stats)
    out = dict(label=label, real=real, reclame_hits=rec[:20],
               top=rows[:15],
               shuffle=dict(n=nshuf, max_len_p95=maxs[int(0.95*nshuf)-1],
                            max_len_median=maxs[nshuf//2],
                            count_p95=counts[int(0.95*nshuf)-1],
                            count_median=counts[nshuf//2]))
    with open(f"data/duplicate_scan_{label}.json", "w") as f:
        json.dump(out, f, indent=1)
    print(f"== {label} ==")
    print("real:", real)
    print("shuffle:", out["shuffle"])
    print("reclame-config hits:", len(rec))
    for r in rec[:10]:
        print("  ", r)
    print("top repeats:")
    for r in rows[:12]:
        print(f"  L={r['L']:3d} {r['page_i']}.{r['line_i']} -> {r['page_j']}.{r['line_j']} "
              f"dist={r['distance']:6d} q={r['quire_i']}->{r['quire_j']} {r['cls']}")
