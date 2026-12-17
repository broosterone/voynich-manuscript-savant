"""Part C - external criterion: ZL separators at row boundaries."""
import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import law, posterior, map_row, boundaries, all_boundaries, map_path
from align_zl import read_lines

SEED = 20261216
PERM = 9999
rng = random.Random(SEED)
law_ = law()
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

post_cache = {}
row_cache = {}


def post_of(w):
    if w not in post_cache:
        post_cache[w] = posterior(w)
        row_cache[w] = map_row(w)
    return post_cache[w], row_cache[w]


def subset_stats(subset, label):
    total = hits = cut1 = cut2 = any_hits = 0
    expected = rand_exp = rand_cut1 = rand_cut2 = 0.0
    dot = [0, 0]
    comma = [0, 0]
    four = [0, 0]
    per_token = []
    for t in subset:
        w = t["w"]
        seps = [p for p, _ in t["seps"]]
        if not seps:
            continue
        post, row = post_of(w)
        if row is None:
            continue
        B = boundaries(w, row)
        cand = list(post)
        total += len(seps)
        h = sum(1 for p in seps if p in B)
        hits += h
        cut1 += sum(1 for p in seps if B and p == B[0])
        cut2 += sum(1 for p in seps if len(B) > 1 and p == B[1])
        for p, ch in t["seps"]:
            if ch == '.':
                dot[0] += p in B
                dot[1] += 1
            elif ch == ',':
                comma[0] += p in B
                comma[1] += 1
        union = set()
        for r in cand:
            union.update(boundaries(w, r))
        any_hits += sum(1 for p in seps if p in union)
        expected += len(seps) * len(B) / (len(w) - 1)
        for p in seps:
            k = sum(1 for r in cand if p in boundaries(w, r))
            rand_exp += k / len(cand)
            rand_cut1 += sum(1 for r in cand if boundaries(w, r) and p == boundaries(w, r)[0]) / len(cand)
            rand_cut2 += sum(1 for r in cand if len(boundaries(w, r)) > 1 and p == boundaries(w, r)[1]) / len(cand)
        r2, path = map_path(w)
        if r2 is not None and path is not None:
            B4 = all_boundaries(w, r2, path)
            four[0] += sum(1 for p in seps if p in B4)
            four[1] += len(seps)
        per_token.append((t["locus"], w, len(post), row, B, seps, h, sum(1 for p in seps if p in union)))
    # permutations
    ge = le = 0
    for _ in range(PERM):
        s = 0
        for t in subset:
            w = t["w"]
            seps = [p for p, _ in t["seps"]]
            if not seps:
                continue
            post, row = post_of(w)
            if row is None:
                continue
            B = boundaries(w, row)
            sampled = rng.sample(range(1, len(w)), len(seps))
            s += sum(1 for p in sampled if p in B)
        if s >= hits:
            ge += 1
        if s <= hits:
            le += 1
    # random-row null
    rge = rle = 0
    rand_hits = []
    for _ in range(PERM):
        s = 0
        for t in subset:
            w = t["w"]
            seps = [p for p, _ in t["seps"]]
            if not seps:
                continue
            post, row = post_of(w)
            if row is None:
                continue
            r = rng.choice(list(post))
            B = boundaries(w, r)
            s += sum(1 for p in seps if p in B)
        rand_hits.append(s)
        if s >= hits:
            rge += 1
        if s <= hits:
            rle += 1
    res = {
        "label": label,
        "tokens": len(per_token),
        "separators": total,
        "map_hits": hits,
        "map_recall": hits / total if total else None,
        "cut1_hits": cut1,
        "cut2_hits": cut2,
        "any_candidate_hits": any_hits,
        "any_candidate_recall": any_hits / total if total else None,
        "dot": dot,
        "comma": comma,
        "four_boundary": four,
        "expected_uniform": expected,
        "expected_uniform_recall": expected / total if total else None,
        "expected_random_row": rand_exp,
        "expected_random_row_recall": rand_exp / total if total else None,
        "expected_random_cut1": rand_cut1,
        "expected_random_cut2": rand_cut2,
        "perm_p_ge": (1 + ge) / (1 + PERM),
        "perm_p_le": (1 + le) / (1 + PERM),
        "random_row_p_map_worse": (1 + rle) / (1 + PERM),
        "random_row_p_map_better": (1 + rge) / (1 + PERM),
        "random_row_mean_hits": sum(rand_hits) / len(rand_hits),
    }
    return res, per_token


single = [t for t in tokens if len(post_of(t["w"])[0]) == 1]
multi = [t for t in tokens if len(post_of(t["w"])[0]) > 1]
print('tokens', len(tokens), 'separators', sum(len(t["seps"]) for t in tokens),
      'single-row', len(single), 'multi-row', len(multi))

out = {"seed": SEED, "permutations": PERM}
all_rows = []
for subset, label in ((tokens, "C1_all"), (single, "C1_single_row"), (multi, "C2_multi_row")):
    res, per_token = subset_stats(subset, label)
    out[label] = res
    for row in per_token:
        all_rows.append([label] + list(row))

Path('data/part_c_zl.json').write_text(json.dumps(out, indent=2))
with open('data/part_c_tokens.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['set', 'locus', 'word', 'n_rows', 'map_row', 'boundaries', 'seps', 'map_hits', 'any_hits'])
    w.writerows(all_rows)
for label in ("C1_all", "C1_single_row", "C2_multi_row"):
    r = out[label]
    print(label, "tokens=%d seps=%d MAP=%d (%.3f) U=%.1f R=%.1f ANY=%d (%.3f)" % (
        r["tokens"], r["separators"], r["map_hits"], r["map_recall"], r["expected_uniform"],
        r["expected_random_row"], r["any_candidate_hits"], r["any_candidate_recall"]))
    print("   cut1=%d (R %.1f) cut2=%d (R %.1f) dots=%s commas=%s four=%s" % (
        r["cut1_hits"], r["expected_random_cut1"], r["cut2_hits"], r["expected_random_cut2"],
        r["dot"], r["comma"], r["four_boundary"]))
    print("   perm p_ge=%.4f p_le=%.4f  random-row: mean=%.1f p(MAP worse)=%.4f p(MAP better)=%.4f" % (
        r["perm_p_ge"], r["perm_p_le"], r["random_row_mean_hits"],
        r["random_row_p_map_worse"], r["random_row_p_map_better"]))
