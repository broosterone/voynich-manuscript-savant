#!/usr/bin/env python3
"""Aggregate feasibility stats for Q22 (repeated dose). No word identities printed."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from parse_ivtff import parse, section, SHARED

def stats(name):
    paras = parse(SHARED / name)
    per_sec = defaultdict(list)
    for p in paras:
        per_sec[section(p["page"])].append(p)
    print("==", name)
    for sec in ["herbal", "balneological", "zodiac", "pharma"]:
        ps = per_sec[sec]
        if not ps: continue
        lens = [len(p["tokens"]) for p in ps]
        lens.sort()
        med = lens[len(lens)//2]
        inst2 = inst3 = inst4 = 0
        dl3 = []; dr3 = []
        firstlast = Counter()
        for p in ps:
            words = [t for _, t in p["tokens"]]
            c = Counter(words)
            for w, k in c.items():
                if k >= 2: inst2 += 1
                if k >= 3: inst3 += 1
                if k >= 4: inst4 += 1
                if k >= 3:
                    pos = [i for i, x in enumerate(words) if x == w]
                    left = set(); right = set()
                    for i in pos:
                        if i > 0: left.add(words[i-1])
                        if i < len(words)-1: right.add(words[i+1])
                    dl3.append(len(left)); dr3.append(len(right))
                    firstlast["first" if 0 in pos else "no"] += 1
                    firstlast["last" if len(words)-1 in pos else "no"] += 1
        n = len(ps)
        print(f" {sec:13s} paras={n:4d} med_tokens={med:3d} inst2={inst2:4d} inst3={inst3:3d} inst4={inst4:3d}")
        if dl3:
            print(f"   {sec:13s} inst3 mean distinct left={sum(dl3)/len(dl3):.2f} right={sum(dr3)/len(dr3):.2f}; starts-at-first={firstlast['first']}/{len(dl3)} ends-at-last={firstlast['last']}/{len(dl3)}")
    # section-level context concentration for words with >=4 occurrences in pharma
    ps = per_sec["pharma"]
    occ = defaultdict(list)
    for p in ps:
        words = [t for _, t in p["tokens"]]
        for i, w in enumerate(words):
            occ[w].append((i, len(words), words))
    rows = []
    for w, lst in occ.items():
        if len(lst) < 4: continue
        left = set(); right = set(); nl = nr = 0
        for i, L, words in lst:
            if i > 0: left.add(words[i-1]); nl += 1
            if i < L-1: right.add(words[i+1]); nr += 1
        rows.append((len(lst), len(left)/max(nl,1), len(right)/max(nr,1)))
    print(f" pharma words with >=4 occ: {len(rows)}")
    if rows:
        import statistics
        print("   mean occ", statistics.mean(r[0] for r in rows), "mean left diversity", statistics.mean(r[1] for r in rows), "mean right diversity", statistics.mean(r[2] for r in rows))
        print("   words with left<right:", sum(1 for r in rows if r[1] < r[2]), "left>right:", sum(1 for r in rows if r[1] > r[2]))

for n in ["ZL3b-n.txt", "IT2a-n.txt"]:
    stats(n)
