#!/usr/bin/env python3
"""Q35 - stroke grouping and the escape clauses of study 128.

Pre-registered in PRE-REGISTRATION.md. Reads data/ZL3b-n.txt and
data/IT2a-n.txt (paragraph-type IVTFF lines, tokens ^[a-z]{1,20}$).
Writes data/results.json.
"""
import json, math, re
from collections import Counter
from functools import lru_cache

import numpy as np

SEED = 20261217
NPERM = 10000
COMPOSITES = ["cth", "ckh", "cph", "cfh", "ch", "sh", "iii", "ii", "eee", "ee"]

def parse_ivtff(path):
    lines = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        raw = raw.rstrip("\n")
        m = re.match(r"^<([^>]*)>\s*(.*)$", raw)
        if not m:
            continue
        locus, body = m.group(1), m.group(2)
        parts = locus.split(",")
        loc, meta = parts[0], (parts[1] if len(parts) > 1 else "")
        if not meta or meta[0] not in "@+*=-" or len(meta) < 2 or meta[1] != "P":
            continue
        body = re.sub(r"<[^>]*>", "", body)
        toks = [t for t in body.split(".") if re.fullmatch(r"[a-z]{1,20}", t)]
        lines.append({"loc": loc, "page": loc.split(".")[0], "tokens": toks})
    return lines

def make_segmenter(grouping):
    order = sorted(grouping, key=lambda g: (-len(g), grouping.index(g)))
    @lru_cache(maxsize=None)
    def seg(word):
        out, i = [], 0
        while i < len(word):
            for g in order:
                if word.startswith(g, i):
                    out.append(g)
                    i += len(g)
                    break
            else:
                out.append(word[i])
                i += 1
        return tuple(out)
    return seg

# ---------- T1: continuation profiles ----------
def t1(corpus):
    res = {}
    for X in sorted({g[0] for g in COMPOSITES}):
        nxt = Counter()
        n = 0
        for line in corpus:
            for w in line["tokens"]:
                for i, c in enumerate(w):
                    if c == X:
                        n += 1
                        nxt[w[i + 1] if i + 1 < len(w) else "END"] += 1
        H = -sum((c / n) * math.log2(c / n) for c in nxt.values()) if n else 0.0
        res[X] = {"n": n, "H_next": round(H, 4),
                  "top": [[k, v, round(v / n, 4)] for k, v in nxt.most_common(8)]}
    return res

# ---------- T2: position homogeneity ----------
def gtest_np(tab):
    tab = np.asarray(tab, dtype=float)
    tot = tab.sum()
    if tot == 0:
        return 0.0
    rs = tab.sum(axis=1, keepdims=True)
    cs = tab.sum(axis=0, keepdims=True)
    nz = tab > 0
    return float(2 * np.sum(tab[nz] * np.log(tab[nz] * tot / (rs * cs)[nz])))

def t2(corpus, rng):
    res = {}
    for g in COMPOSITES:
        X, Y = g[0], g[-1]
        followed, pos = [], []
        for line in corpus:
            for w in line["tokens"]:
                for i, c in enumerate(w):
                    if c != X:
                        continue
                    pos.append(0 if i == 0 else (2 if i == len(w) - 1 else 1))
                    followed.append(1 if (i + 1 < len(w) and w[i + 1] == Y) else 0)
        followed = np.array(followed, dtype=np.int8)
        pos = np.array(pos, dtype=np.int8)
        n = len(followed)
        tab = np.zeros((2, 3), dtype=int)
        for a in (0, 1):
            for j in range(3):
                tab[a, j] = int(np.sum((followed == a) & (pos == j)))
        G = gtest_np(tab)
        masks = [pos == j for j in range(3)]
        cnt = 0
        batch = 500
        done = 0
        while done < NPERM:
            b = min(batch, NPERM - done)
            arr = np.tile(followed, (b, 1))
            arr = rng.permuted(arr, axis=1)
            x1 = np.stack([arr[:, m].sum(axis=1) for m in masks], axis=1)  # followed=1 counts
            cj = np.array([int(m.sum()) for m in masks])
            n1 = int(followed.sum())
            x0 = cj[None, :] - x1
            for r in range(b):
                t = np.stack([x1[r], x0[r]])
                if gtest_np(t) >= G - 1e-12:
                    cnt += 1
            done += b
        res[g] = {"table": tab.tolist(), "G": round(G, 4),
                  "p": round((cnt + 1) / (NPERM + 1), 5), "n": n}
    return res

# ---------- T3: grouped vs split model selection ----------
def cv_bits(corpus, seg):
    pages = sorted({l["page"] for l in corpus})
    parity = {p: i % 2 for i, p in enumerate(pages)}
    total, nwords = 0.0, 0
    for train_parity in (0, 1):
        cnt = Counter()
        for l in corpus:
            if parity[l["page"]] == train_parity:
                for w in l["tokens"]:
                    cnt.update(seg(w))
        N = sum(cnt.values())
        denom = N + 0.5 * len(cnt)
        for l in corpus:
            if parity[l["page"]] == train_parity:
                continue
            for w in l["tokens"]:
                nwords += 1
                for u in seg(w):
                    total += math.log2((cnt.get(u, 0) + 0.5) / denom)
    return total / nwords

def bic_bits(corpus, seg):
    cnt = Counter()
    for l in corpus:
        for w in l["tokens"]:
            cnt.update(seg(w))
    N = sum(cnt.values())
    ll = sum(c * math.log(c / N) for c in cnt.values())
    return (-2 * ll + len(cnt) * math.log(N)) / (2 * math.log(2))

def t3(corpus, grouping):
    res = {}
    base_seg = make_segmenter(grouping)
    for g in COMPOSITES:
        A = base_seg
        B = make_segmenter([x for x in grouping if x != g])
        ba, bb = cv_bits(corpus, A), cv_bits(corpus, B)
        res[g] = {"bits_A": round(ba, 5), "bits_B": round(bb, 5),
                  "delta_bits_per_word": round(bb - ba, 5),
                  "delta_BIC_bits": round(bic_bits(corpus, B) - bic_bits(corpus, A), 2)}
    for pair in ("ok", "qo", "ai"):
        A = make_segmenter(grouping + [pair])
        B = base_seg
        ba, bb = cv_bits(corpus, A), cv_bits(corpus, B)
        res["control_" + pair] = {"bits_merged": round(ba, 5),
                                  "bits_split": round(bb, 5),
                                  "delta_bits_per_word": round(bb - ba, 5)}
    return res

def main():
    corpora = {"ZL": parse_ivtff("data/ZL3b-n.txt"), "IT": parse_ivtff("data/IT2a-n.txt")}
    meta = {k: {"lines": len(v), "tokens": sum(len(l["tokens"]) for l in v)} for k, v in corpora.items()}
    out = {"meta": meta, "NPERM": NPERM, "seed": SEED,
           "T1": {k: t1(v) for k, v in corpora.items()},
           "T2": {k: t2(v, np.random.default_rng(SEED)) for k, v in corpora.items()},
           "T3": {k: t3(v, COMPOSITES) for k, v in corpora.items()}}
    with open("data/results.json", "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(json.dumps(meta))

if __name__ == "__main__":
    main()
