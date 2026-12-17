#!/usr/bin/env python3
"""Experiment 2: PMI of adjacent word pairs, class-PMI decomposition and
formulaicity check. Writes data/exp2_results.json and data/exp2_top_<corpus>.csv.
"""
import json
from collections import Counter

import numpy as np

from b8lib import load_corpus, suffix_class

SEED = 20261216
CORPORA = ["ZL", "IT", "LATIN", "TIMM", "NAIBBE"]
MIN_WORD = 20
MIN_PAIR = 10


def pair_list(lines):
    out = []
    for line in lines:
        for i in range(1, len(line)):
            out.append((line[i - 1], line[i]))
    return out


def shuffle_lines(lines, seed):
    rng = np.random.RandomState(seed)
    return [list(rng.permutation(line)) for line in lines]


def pmi_table(lines):
    """PMI over the restricted pair stream (both words in the >=MIN_WORD token
    set, pair count >= MIN_PAIR). Marginals are taken from the same stream."""
    tok = Counter()
    for line in lines:
        tok.update(line)
    words = {w for w, n in tok.items() if n >= MIN_WORD}
    pc = Counter(p for p in pair_list(lines) if p[0] in words and p[1] in words)
    pc = Counter({p: n for p, n in pc.items() if n >= MIN_PAIR})
    N = sum(pc.values())
    mx, my = Counter(), Counter()
    for (x, y), n in pc.items():
        mx[x] += n
        my[y] += n
    table = {}
    for (x, y), n in pc.items():
        table[(x, y)] = {
            "n": n,
            "pmi": float(np.log2(N * n / (mx[x] * my[y]))),
        }
    return table, N


def class_pmi(table):
    """PMI of the suffix classes of the same pairs, same stream."""
    cc = Counter()
    cx, cy = Counter(), Counter()
    for (x, y), d in table.items():
        k = (suffix_class(x), suffix_class(y))
        cc[k] += d["n"]
    for (a, b), n in cc.items():
        cx[a] += n
        cy[b] += n
    N = sum(cc.values())
    out = {}
    for (x, y) in table:
        a, b = suffix_class(x), suffix_class(y)
        out[(x, y)] = float(np.log2(N * cc[(a, b)] / (cx[a] * cy[b])))
    return out


def trigram_contexts(lines):
    """Count, per pair, left and right trigram contexts."""
    ctx = {}
    for line in lines:
        for i in range(1, len(line)):
            p = (line[i - 1], line[i])
            d = ctx.setdefault(p, Counter())
            if i + 1 < len(line):
                d[("R", line[i + 1])] += 1
            if i - 2 >= 0:
                d[("L", line[i - 2])] += 1
    return ctx


def analyze(name, lines):
    table, N = pmi_table(lines)
    cpm = class_pmi(table)
    ctx = trigram_contexts(lines)
    # shuffled floor
    sh_table, _ = pmi_table(shuffle_lines(lines, SEED))
    sh_pmis = np.array([d["pmi"] for d in sh_table.values()])
    floor99 = float(np.percentile(sh_pmis, 99)) if len(sh_pmis) else float("nan")
    floor_max = float(sh_pmis.max()) if len(sh_pmis) else float("nan")
    # tops
    rows = []
    for (x, y), d in table.items():
        n = d["n"]
        p = d["pmi"]
        cp = cpm[(x, y)]
        d2 = ctx.get((x, y), Counter())
        dom = max(d2.values()) / n if d2 else 0.0
        dom_ctx = d2.most_common(1)[0][0] if d2 else None
        rows.append({
            "x": x, "y": y, "n": n, "pmi": p, "class_pmi": cp,
            "ratio": (cp / p) if p > 0 else None,
            "dom_share": dom,
            "dom_ctx": f"{dom_ctx[0]}:{dom_ctx[1]}" if dom_ctx else None,
        })
    top_pmi = sorted(rows, key=lambda r: -r["pmi"])[:50]
    top_npmi = sorted(rows, key=lambda r: -(r["n"] * r["pmi"]))[:50]
    ratios = [r["ratio"] for r in top_pmi if r["ratio"] is not None]
    shares = [r["dom_share"] for r in top_pmi]
    res = {
        "n_pairs_total": N,
        "n_distinct_pairs": len(table),
        "shuffled_pmi_p99": floor99,
        "shuffled_pmi_max": floor_max,
        "top50_pmi_median": float(np.median([r["pmi"] for r in top_pmi])),
        "top50_class_ratio_median": float(np.median(ratios)) if ratios else None,
        "top50_dom_share_median": float(np.median(shares)),
        "top50_class_ratio_ge_0.5": int(sum(1 for r in ratios if r >= 0.5)),
        "top50_dom_share_ge_0.5": int(sum(1 for r in shares if r >= 0.5)),
        "top_pmi": top_pmi,
        "top_npmi": top_npmi,
    }
    return res


if __name__ == "__main__":
    out = {}
    for name in CORPORA:
        lines = load_corpus(name)
        res = analyze(name, lines)
        out[name] = res
        print(f"{name}: pairs={res['n_distinct_pairs']} floor99={res['shuffled_pmi_p99']:.2f} "
              f"top50 med pmi={res['top50_pmi_median']:.2f} class-ratio med={res['top50_class_ratio_median']} "
              f"dom-share med={res['top50_dom_share_median']:.2f}", flush=True)
        with open(f"data/exp2_top_{name}.csv", "w") as fh:
            fh.write("rank,x,y,n,pmi,class_pmi,ratio,dom_share,dom_ctx\n")
            for i, r in enumerate(res["top_pmi"], 1):
                ratio = "" if r["ratio"] is None else round(r["ratio"], 3)
                fh.write(f"{i},{r['x']},{r['y']},{r['n']},{r['pmi']:.4f},{r['class_pmi']:.4f},"
                         f"{ratio},{r['dom_share']:.3f},{r['dom_ctx']}\n")
    with open("data/exp2_results.json", "w") as fh:
        json.dump(out, fh, indent=1)
    print("done")
