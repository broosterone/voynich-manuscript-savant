#!/usr/bin/env python3
"""EXPLORATORY (post-hoc extension of T4): fuzzy page-pair similarity.

For every pair of pages, count the 4-grams (sets) shared and normalise by the smaller
page's 4-gram set size. A duplicated passage with spelling variants would give a pair
far above the bulk of the distribution.
"""
import json, sys
from collections import defaultdict
from parse_ivtff import parse
from extract_quires import folio_num
from quire_map import quire_of_folio

def ngrams(toks, n=4):
    return {tuple(toks[i:i+n]) for i in range(len(toks) - n + 1)}

if __name__ == "__main__":
    path = sys.argv[1]
    label = sys.argv[2] if len(sys.argv) > 2 else "zl"
    pages, order = parse(path)
    sets = {}
    for p in order:
        toks = [t for line in pages[p] for t in line]
        g = ngrams(toks)
        if g:
            sets[p] = g
    inv = defaultdict(set)
    for p, g in sets.items():
        for x in g:
            inv[x].add(p)
    shared = defaultdict(int)
    for x, ps in inv.items():
        if len(ps) < 2 or len(ps) > 60:   # very common 4-grams carry no pair information
            continue
        ps = sorted(ps)
        for a in range(len(ps)):
            for b in range(a + 1, len(ps)):
                shared[(ps[a], ps[b])] += 1
    rows = []
    for (a, b), n in shared.items():
        denom = min(len(sets[a]), len(sets[b]))
        if n >= 2:
            rows.append(dict(page_a=a, page_b=b, shared=n, score=n / denom,
                             quire_a=quire_of_folio(folio_num(a)),
                             quire_b=quire_of_folio(folio_num(b))))
    rows.sort(key=lambda r: -r["score"])
    scores = sorted(r["score"] for r in rows)
    max_shared = max(shared.values()) if shared else 0
    out = dict(label=label, n_pairs=len(rows), max_shared_4gram=max_shared,
               p50=scores[len(scores)//2] if scores else None,
               p99=scores[int(0.99*len(scores))] if scores else None,
               p999=scores[int(0.999*len(scores))] if scores else None,
               top=rows[:25])
    with open(f"data/fuzzy_page_scan_{label}.json", "w") as f:
        json.dump(out, f, indent=1)
    print(f"== {label} == pairs with >=2 shared 4-grams: {len(rows)}  max shared: {max_shared}")
    if scores:
        print(f"p50={out['p50']:.3f} p99={out['p99']:.3f} p999={out['p999']:.3f}")
    for r in rows[:15]:
        print(f"  {r['page_a']:>7s} {r['page_b']:>7s}  shared={r['shared']:3d} "
              f"score={r['score']:.3f}  q{r['quire_a']}->q{r['quire_b']}")
