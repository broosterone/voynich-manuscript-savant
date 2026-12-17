"""Exploratory extension of Part C: compare row-choice rules on ZL separators.

Not pre-registered (the pre-registration only fixed MAP / uniform / random row /
ANY in Part C). Reported as exploratory.
"""
import csv
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import law, posterior, map_row, boundaries, attestation
from align_zl import read_lines

SEED = 20261216
PERM = 9999
rng = random.Random(SEED)
law_ = law()
att = attestation()
DATA = Path('data')

it = read_lines(DATA / 'IT2a-n.txt')
zl = read_lines(DATA / 'ZL3b-n.txt')
zl_by = defaultdict(list)
for locus, chars, seps, flags in zl:
    zl_by[locus].append((chars, seps, flags))

tokens = []
for locus, chars, seps, flags in it:
    matched = None
    for zchars, zseps, zflags in zl_by.get(locus, []):
        if zchars == chars:
            matched = (zseps, zflags)
            break
    if matched is None:
        continue
    zseps, zflags = matched
    cuts = sorted(set(seps) | {0, len(chars)})
    for a, b in zip(cuts, cuts[1:]):
        if b <= a:
            continue
        if any(a < p < b for p in flags | zflags):
            continue
        w = chars[a:b]
        if not law_.candidates(w):
            continue
        internal = [(p - a, zseps[p]) for p in sorted(zseps) if a < p < b]
        tokens.append({"locus": locus, "w": w, "seps": internal})

cache = {}


def info(w):
    if w in cache:
        return cache[w]
    post = posterior(w)
    paths = defaultdict(list)
    for row, x, y, z, weight in law_.candidates(w):
        paths[row].append((x, y, z))
    scores = {}
    for r, plist in paths.items():
        best = -1e18
        for x, y, z in plist:
            a, b, c, d = law_.rows[r]
            s = sum(math.log1p(att.get(p, 0)) for p in (a, b, c, x, y, z, d) if p)
            best = max(best, s)
        scores[r] = best
    sb = max(scores.values())
    top = [r for r in scores if scores[r] == sb]
    attest = None
    if len(top) == 1:
        attest = top[0]
    else:
        pb = max(post[r] for r in top)
        tt = [r for r in top if post[r] == pb]
        attest = tt[0] if len(tt) == 1 else None
    groups = defaultdict(float)
    for r, p in post.items():
        a, b, c, d = law_.rows[r]
        groups[(len(a) + len(b) + len(c), len(w) - len(d))] += p
    gb = max(groups.values())
    gt = [g for g, p in groups.items() if p == gb]
    split = None
    if len(gt) == 1:
        inside = {r: p for r, p in post.items()
                  if (len(law_.rows[r][0]) + len(law_.rows[r][1]) + len(law_.rows[r][2]), len(w) - len(law_.rows[r][3])) == gt[0]}
        pb = max(inside.values())
        tt = [r for r, p in inside.items() if p == pb]
        split = tt[0] if len(tt) == 1 else None
    cache[w] = (post, attest, split)
    return cache[w]


multi = [t for t in tokens if len(info(t["w"])[0]) > 1 and t["seps"]]
rules = ["MAP", "ATTEST", "SPLIT"]
hits = {r: 0 for r in rules}
total = 0
any_hits = 0
rand_exp = 0.0
rows_out = []
for t in multi:
    w = t["w"]
    seps = [p for p, _ in t["seps"]]
    post, attest, split = info(w)
    mapr = map_row(w)
    total += len(seps)
    for name, row in (("MAP", mapr), ("ATTEST", attest), ("SPLIT", split)):
        if row is None:
            continue
        B = boundaries(w, row)
        hits[name] += sum(1 for p in seps if p in B)
    union = set()
    for r in post:
        union.update(boundaries(w, r))
    any_hits += sum(1 for p in seps if p in union)
    for p in seps:
        rand_exp += sum(1 for r in post if p in boundaries(w, r)) / len(post)
    rows_out.append({"word": w, "seps": "|".join(map(str, seps)),
                     "map_row": mapr, "map_b": "|".join(map(str, boundaries(w, mapr))) if mapr is not None else "",
                     "attest_row": attest, "split_row": split, "n_rows": len(post)})

out = {"cases": len(multi), "separators": total, "MAP": hits["MAP"], "ATTEST": hits["ATTEST"],
       "SPLIT": hits["SPLIT"], "ANY": any_hits, "random_row_expected": rand_exp}
Path('data/part_c_extra.json').write_text(json.dumps(out, indent=2))
with open('data/part_c_extra_tokens.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(rows_out[0]))
    wr.writeheader()
    wr.writerows(rows_out)
print(json.dumps(out, indent=2))
