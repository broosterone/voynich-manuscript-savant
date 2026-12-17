"""Part B - row recovery with known truth (simulation controls)."""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import law, attestation, posterior, wilson

SEED = 20261216
N = 20000
rng = random.Random(SEED)
law_ = law()
att = attestation()
rows = law_.rows
row_counts = law_.row_counts
row_idx = {r: i for i, r in enumerate(rows)}
subs = law_.sub4


def pick(dist):
    keys = list(dist)
    cum = []
    s = 0
    for k in keys:
        s += dist[k]
        cum.append(s)
    r = rng.random() * s
    for k, c in zip(keys, cum):
        if r < c:
            return k
    return keys[-1]


def form(row, x, y, z):
    a, b, c, d = row
    return a + b + c + x + y + z + d or 'd'


def pick_row():
    r = rng.random() * sum(row_counts)
    acc = 0
    for rr, n in zip(rows, row_counts):
        acc += n
        if r < acc:
            return rr
    return rows[-1]


def rules(w, truth):
    post = posterior(w)
    if not post:
        return {}
    out = {}
    best = max(post.values())
    top = [r for r, p in post.items() if p == best]
    out['MAP'] = top[0] if len(top) == 1 else None
    groups = defaultdict(float)
    for r, p in post.items():
        a, bb, c, d = law_.rows[r]
        groups[(len(a) + len(bb) + len(c), len(w) - len(d))] += p
    gbest = max(groups.values())
    gtop = [g for g, p in groups.items() if p == gbest]
    if len(gtop) == 1:
        g = gtop[0]
        inside = {r: p for r, p in post.items()
                  if (len(law_.rows[r][0]) + len(law_.rows[r][1]) + len(law_.rows[r][2]),
                      len(w) - len(law_.rows[r][3])) == g}
        bb = max(inside.values())
        tt = [r for r, p in inside.items() if p == bb]
        out['SPLIT'] = tt[0] if len(tt) == 1 else None
    else:
        out['SPLIT'] = None
    paths = defaultdict(list)
    for row, x, y, z, weight in law_.candidates(w):
        paths[row].append((x, y, z))
    scores = {}
    for r, plist in paths.items():
        best_s = -1e18
        for x, y, z in plist:
            a, b, c, d = law_.rows[r]
            pieces = [a, b, c, x, y, z, d]
            s = sum(math.log1p(att.get(p, 0)) for p in pieces if p)
            best_s = max(best_s, s)
        scores[r] = best_s
    sbest = max(scores.values())
    stop = [r for r, s in scores.items() if s == sbest]
    if len(stop) == 1:
        out['ATTEST'] = stop[0]
    else:
        bb = max(post[r] for r in stop)
        tt = [r for r in stop if post[r] == bb]
        out['ATTEST'] = tt[0] if len(tt) == 1 else None
    out['RANDOM'] = rng.choice(list(post))
    out['ORACLE'] = truth
    return out


def run(uniform_rows, label):
    hits = Counter()
    total = 0
    per_case = []
    for _ in range(N):
        row = rng.choice(rows) if uniform_rows else pick_row()
        x = pick(subs[0])
        y = pick(subs[1])
        z = pick(subs[2])
        w = form(row, x, y, z)
        post = posterior(w)
        if len(post) < 2:
            continue
        truth = row_idx[row]
        r = rules(w, truth)
        total += 1
        per_case.append((w, truth, r))
        for name, choice in r.items():
            if choice == truth:
                hits[name] += 1
    res = {"label": label, "ambiguous_cases": total}
    for name in ['MAP', 'SPLIT', 'ATTEST', 'RANDOM', 'ORACLE']:
        k = hits[name]
        lo, hi = wilson(k, total)
        res[name] = {"accuracy": k / total, "ci95": [lo, hi], "correct": k}
    for other in ['SPLIT', 'ATTEST', 'RANDOM']:
        b = c = 0
        for w, truth, r in per_case:
            m = r['MAP'] == truth
            o = r[other] == truth
            if m and not o:
                b += 1
            elif o and not m:
                c += 1
        n = b + c
        p = 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(0, min(b, c) + 1)) / 2 ** n)
        res["mcnemar_MAP_vs_" + other] = {"map_only": b, other + "_only": c, "p_two_sided": p}
    buckets = defaultdict(lambda: [0, 0])
    shares = defaultdict(list)
    for w, truth, r in per_case:
        post = posterior(w)
        best = max(post.values())
        idx = min(int(best / 0.2), 4)
        buckets[idx][0] += 1
        buckets[idx][1] += 1 if r['MAP'] == truth else 0
        shares[idx].append(best)
    res['calibration'] = {}
    for i, v in sorted(buckets.items()):
        key = "%.1f-%.1f" % (i * 0.2, (i + 1) * 0.2)
        res['calibration'][key] = {
            "n": v[0],
            "accuracy": v[1] / v[0] if v[0] else None,
            "mean_map_share": sum(shares[i]) / len(shares[i]),
        }
    return res


out = {"seed": SEED, "draws": N, "B1_law_prior": run(False, "B1_law_prior"), "B2_uniform_row_prior": run(True, "B2_uniform_row_prior")}
Path("data/part_b_simulation.json").write_text(json.dumps(out, indent=2))
for key in ("B1_law_prior", "B2_uniform_row_prior"):
    r = out[key]
    print(key, "ambiguous", r["ambiguous_cases"])
    for name in ("MAP", "SPLIT", "ATTEST", "RANDOM", "ORACLE"):
        print("  %-7s %.4f  CI [%.4f, %.4f]" % (name, r[name]["accuracy"], *r[name]["ci95"]))
    for other in ("SPLIT", "ATTEST", "RANDOM"):
        m = r["mcnemar_MAP_vs_" + other]
        print("  MAP vs %-6s map_only=%d other_only=%d p=%.4g" % (other, m["map_only"], m[other + "_only"], m["p_two_sided"]))
    for k, v in r["calibration"].items():
        print("  cal %s n=%d acc=%s share=%.3f" % (k, v["n"], "%.3f" % v["accuracy"] if v["accuracy"] is not None else "NA", v["mean_map_share"]))
