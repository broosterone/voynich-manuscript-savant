#!/usr/bin/env python3
"""T3: anagram classes (C3 uniformity proxy + C2b context homogeneity).

- X2 on the first (and last) sign of every word, conditional on its bag:
  under H each position is uniform over the multiset, so
  X2 = sum_c 2 n_c ln2 KL(obs || uniform) has E[X2] = df = sum_c (m_c - 1).
- C2b: within bags with >= 60 tokens and >= 2 forms, plug-in I(form; next word),
  pooled over classes; 199 within-class permutations for the null.
Writes data/t3_results.json and data/t3_top_classes.csv.
"""
import json
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np

from q36lib import DATA, entropy, load_corpora, to_units

MIN_X2 = 30
MIN_CTX = 60
NPERM = 199
SEED = 20261217


def classes_of(unit_lines):
    cls = defaultdict(list)
    for ln in unit_lines:
        for us in ln:
            cls[tuple(sorted(us))].append(us)
    return cls


def x2_position(tokens, pos):
    """Aggregate chi-square of the sign at position pos vs uniform over the bag."""
    x2, df, n_used = 0.0, 0, 0
    for bag, toks in tokens.items():
        if len(toks) < MIN_X2 or len(bag) < 2:
            continue
        first = Counter(t[pos] for t in toks if len(t) > pos)
        if sum(first.values()) < MIN_X2:
            continue
        n = sum(first.values())
        # uniform expectation: each sign of the bag with its multiplicity
        p = {s: bag.count(s) / len(bag) for s in set(bag)}
        for s, k in first.items():
            e = n * p[s]
            if e > 0:
                x2 += (k - e) ** 2 / e
        df += len(set(bag)) - 1
        n_used += n
    return {"X2": x2, "df": df, "X2_over_df": x2 / df if df else float("nan"),
            "n_used": n_used}


def ent(counts):
    return entropy(list(counts.values()))


def mi_pairs(labels_a, labels_b):
    joint = Counter(zip(labels_a, labels_b))
    ca, cb = Counter(labels_a), Counter(labels_b)
    n = sum(joint.values())
    mi = 0.0
    for (a, b), k in joint.items():
        mi += k / n * math.log2((k / n) / ((ca[a] / n) * (cb[b] / n)))
    return mi


def context_test(unit_lines, vocab_min=5):
    toks = []  # (bag, form, next_word)
    for ln in unit_lines:
        for i in range(len(ln) - 1):
            toks.append((tuple(sorted(ln[i])), ln[i], ln[i + 1]))
    counts = Counter(t[2] for t in toks)
    def norm(w):
        return w if counts[w] >= vocab_min else ("OTHER",)
    per_class = defaultdict(list)
    for bag, form, nxt in toks:
        per_class[bag].append((form, norm(nxt)))
    classes = {b: v for b, v in per_class.items()
               if len(v) >= MIN_CTX and len({f for f, _ in v}) >= 2}
    forms = [f for v in classes.values() for f, _ in v]
    nxts = [w for v in classes.values() for _, w in v]
    # class boundaries for within-class permutation
    sizes = [len(v) for v in classes.values()]
    bounds = np.concatenate([[0], np.cumsum(sizes)])
    obs = 0.0
    start = 0
    for v in classes.values():
        obs += mi_pairs([f for f, _ in v], [w for _, w in v])
    rng = np.random.default_rng(SEED)
    null = np.empty(NPERM)
    for i in range(NPERM):
        tot = 0.0
        for j, v in enumerate(classes.values()):
            idx = np.arange(bounds[j], bounds[j + 1])
            perm = rng.permutation(len(v))
            fs = [forms[k] for k in idx[perm]]
            ws = [nxts[k] for k in idx]
            tot += mi_pairs(fs, ws)
        null[i] = tot
    z = (obs - null.mean()) / null.std(ddof=1) if null.std(ddof=1) > 0 else float("nan")
    return {"n_classes": len(classes), "n_tokens": int(sum(sizes)),
            "I_obs": obs, "null_mean": float(null.mean()),
            "null_sd": float(null.std(ddof=1)), "z": float(z),
            "reject_C2b": bool(z >= 3.0)}


def main():
    names = sys.argv[1:] or ["ZL", "IT", "LATIN", "ITALIAN", "HEBREW"]
    corp = load_corpora()
    out = {}
    rows = []
    for name in names:
        lines, kind = corp[name]
        ul = to_units(lines, kind)
        cls = classes_of(ul)
        first = x2_position(cls, 0)
        last = x2_position(cls, -1)
        ctx = context_test(ul)
        sizes = sorted((len(v) for v in cls.values()), reverse=True)
        out[name] = {"n_words": sum(len(v) for v in cls.values()),
                     "n_classes": len(cls), "largest_classes": sizes[:10],
                     "first": first, "last": last, "context": ctx,
                     "reject_C3": bool(first["X2_over_df"] > 2.0)}
        print(f"{name}: classes={len(cls)} first X2/df={first['X2_over_df']:.2f} "
              f"(df={first['df']}) last X2/df={last['X2_over_df']:.2f} "
              f"ctx z={ctx['z']:.1f} -> C2b_rej={ctx['reject_C2b']}", flush=True)
        if name in ("ZL", "IT"):
            for bag, toks in sorted(cls.items(), key=lambda kv: -len(kv[1]))[:15]:
                forms = Counter("".join(t) for t in toks)
                top = ", ".join(f"{f}:{k}" for f, k in forms.most_common(4))
                rows.append(f"{name},{'|'.join(bag)},{len(toks)},{len(forms)},{top}")
    with open(os.path.join(DATA, "t3_results.json"), "w") as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(DATA, "t3_top_classes.csv"), "w") as f:
        f.write("corpus,bag,n_tokens,n_forms,top_forms\n" + "\n".join(rows) + "\n")
    print("done")


if __name__ == "__main__":
    main()
