#!/usr/bin/env python3
"""Distribution of left/right context set sizes for repeated words. Aggregate only."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from parse_ivtff import parse, section, SHARED

def run(name):
    paras = parse(SHARED / name)
    per = defaultdict(list)
    for p in paras:
        per[section(p["page"])].append(p)
    print("==", name)
    for sec in ["herbal", "balneological", "zodiac", "pharma"]:
        ps = per[sec]
        rows = []
        for p in ps:
            words = [t for _, t in p["tokens"]]
            c = Counter(words)
            for w, k in c.items():
                if k < 2: continue
                pos = [i for i, x in enumerate(words) if x == w]
                both = [i for i in pos if i > 0 and i < len(words)-1]
                if len(both) < 2: continue
                L = {words[i-1] for i in both}; R = {words[i+1] for i in both}
                rows.append((len(both), len(L), len(R)))
        n = len(rows)
        if not n: continue
        singleL = sum(1 for k,l,r in rows if l == 1)
        singleR = sum(1 for k,l,r in rows if r == 1)
        print(f" {sec:13s} instances(k>=2,both)={n:4d} single_left={singleL:3d} single_right={singleR:3d} "
              f"L<R={sum(1 for k,l,r in rows if l<r):3d} L>R={sum(1 for k,l,r in rows if l>r):3d} L==R={sum(1 for k,l,r in rows if l==r):3d}")
        # max repeat count in a paragraph
        mx = Counter()
        for p in ps:
            words = [t for _, t in p["tokens"]]
            c = Counter(words)
            m = max(c.values()) if c else 0
            mx[m] += 1
        print("   max repeat per paragraph:", dict(sorted(mx.items())))

run("ZL3b-n.txt")
run("IT2a-n.txt")
