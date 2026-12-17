"""Context consistency of multiset-class members vs reference pair sets.

For every pair of distinct word types in the same multiset class (each type
>= MIN_TOK occurrences), compare the cosine similarity of their next/previous
word profiles with:
  SELF : split-half reliability of a single type (noise ceiling)
  RAND : pairs matched on frequency decile, different class
  OVER : same length and sign-set Jaccard >= 0.8, different multiset
Primary test: stratum-preserving permutation of the candidate pairs.
"""
import json, math, random, sys
from collections import Counter, defaultdict
sys.path.insert(0, "src")
from common import *

BOUND = "|"
MIN_TOK = 10
MIN_CLASS_TOK = 30
MAX_CLASS = 6
N_PERM = 2000

def profiles(tokens):
    nxt = defaultdict(Counter); prv = defaultdict(Counter)
    seq = [BOUND] + tokens + [BOUND]
    for i, t in enumerate(tokens, start=1):
        nxt[t][seq[i + 1]] += 1
        prv[t][seq[i - 1]] += 1
    return nxt, prv

def cosine(a, b):
    if not a or not b:
        return 0.0
    ia = set(a); ib = set(b)
    dot = sum(a[k] * b[k] for k in ia & ib)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0

def pair_sim(nxt, prv, a, b):
    return 0.5 * (cosine(nxt[a], nxt[b]) + cosine(prv[a], prv[b]))

def deciles(counts, edges):
    d = {}
    for t, n in counts.items():
        k = 0
        while k < len(edges) and n > edges[k]:
            k += 1
        d[t] = k
    return d

def mean(v):
    return sum(v) / len(v) if v else float("nan")

def consistency(tokens, label, seed=41, n_rand_mult=20):
    rng = random.Random(seed)
    tc = Counter(tokens)
    classes = defaultdict(list)
    for t in tc:
        classes[multiset_key(t)].append(t)
    nxt, prv = profiles(tokens)
    freqs = sorted(tc.values())
    edges = [freqs[min(len(freqs) - 1, int(q * len(freqs)))] for q in (0.5, 0.75, 0.9, 0.97)]
    dec = deciles(tc, edges)

    cand = []
    for m, members in classes.items():
        mem = [t for t in members if tc[t] >= MIN_TOK]
        if len(mem) < 2 or len(members) > MAX_CLASS:
            continue
        if sum(tc[t] for t in mem) < MIN_CLASS_TOK:
            continue
        for i in range(len(mem)):
            for j in range(i + 1, len(mem)):
                cand.append((mem[i], mem[j]))
    cand_sims = [pair_sim(nxt, prv, a, b) for a, b in cand]

    # SELF: split-half reliability
    self_sims = []
    for t, n in sorted(tc.items()):
        if n < 2 * MIN_TOK:
            continue
        occ = [i for i, w in enumerate(tokens) if w == t]
        rng.shuffle(occ)
        h1 = set(occ[: len(occ) // 2])
        na = Counter(); pa = Counter(); nb = Counter(); pb = Counter()
        for i in occ:
            if i in h1:
                if i + 1 < len(tokens): na[tokens[i + 1]] += 1
                pa[tokens[i - 1]] += 1
            else:
                if i + 1 < len(tokens): nb[tokens[i + 1]] += 1
                pb[tokens[i - 1]] += 1
        self_sims.append(0.5 * (cosine(na, nb) + cosine(pa, pb)))

    # RAND pairs matched on joint deciles
    ts = [t for t in tc if tc[t] >= MIN_TOK]
    by_dec = defaultdict(list)
    for t in ts:
        by_dec[dec[t]].append(t)
    rand_sims = []
    for a, b in cand:
        pa = [x for x in by_dec[dec[a]] if multiset_key(x) != multiset_key(a)]
        pb = [x for x in by_dec[dec[b]] if multiset_key(x) != multiset_key(b)]
        for _ in range(n_rand_mult):
            if pa and pb:
                rand_sims.append(pair_sim(nxt, prv, rng.choice(pa), rng.choice(pb)))

    # OVER pairs: same length, sign-set Jaccard >= 0.8, different multiset
    over_sims = []
    types = ts
    for a, b in cand:
        sa = set(a)
        for x in types:
            if len(x) != len(a) or multiset_key(x) == multiset_key(a):
                continue
            if len(set(x) & sa) / len(set(x) | sa) >= 0.8:
                over_sims.append(pair_sim(nxt, prv, a, x))

    # permutation test: one random pair per candidate, same decile strata
    obs = mean(cand_sims)
    pools = {d: [x for x in ts if dec[x] == d] for d in set(dec.values())}
    cache = {}
    def cached_sim(x, y):
        k = (x, y) if x <= y else (y, x)
        if k not in cache:
            cache[k] = pair_sim(nxt, prv, x, y)
        return cache[k]
    null_means = []
    for _ in range(N_PERM):
        vals = []
        for a, b in cand:
            pa = pools[dec[a]]; pb = pools[dec[b]]
            vals.append(cached_sim(rng.choice(pa), rng.choice(pb)))
        null_means.append(mean(vals))
    n_ge = sum(1 for v in null_means if v >= obs)
    p_perm = (n_ge + 1) / (N_PERM + 1)
    null_mean = mean(null_means)

    def summ(v):
        return {"n": len(v), "mean": round(mean(v), 4) if v else None,
                "median": round(sorted(v)[len(v) // 2], 4) if v else None}
    gate_mid = (0.5 * (mean(self_sims) - null_mean) + null_mean) if self_sims else None
    return {
        "label": label,
        "candidates": summ(cand_sims), "self": summ(self_sims),
        "rand": summ(rand_sims), "over": summ(over_sims),
        "perm_p": p_perm, "perm_null_mean": round(null_mean, 4),
        "gate_midpoint": round(gate_mid, 4) if gate_mid is not None else None,
        "gate_pass_vs_rand": p_perm < 0.01,
        "gate_pass_effect": (obs >= gate_mid) if gate_mid is not None else None,
        "candidate_pairs": [list(p) for p in cand[:60]],
    }

if __name__ == "__main__":
    out = {}
    N = 20000
    for name in ["ZL", "IT", "GC"]:
        toks = load_manuscript(name)
        out["manuscript_" + name] = consistency(toks, name)
        sh = list(toks); random.Random(7).shuffle(sh)
        out["manuscript_shuf_" + name] = consistency(sh, name + "_shuf")
    latin = clean_alpha(load_latin(N))
    out["ana1_Latin"] = consistency(anagram_cipher(latin, "ana1"), "ana1_Latin")
    out["rand_Latin"] = consistency(random_multiset(anagram_cipher(latin, "ana1")), "rand_Latin")
    italian = clean_alpha(load_italian(N))
    out["ana1_Italian"] = consistency(anagram_cipher(italian, "ana1"), "ana1_Italian")
    out["rand_Italian"] = consistency(random_multiset(anagram_cipher(italian, "ana1")), "rand_Italian")
    json.dump(out, open("data/b3_consistency.json", "w"), indent=1)
    for k, v in out.items():
        print(k, "cand", v["candidates"]["mean"], "self", v["self"]["mean"], "rand", v["rand"]["mean"],
              "over", v["over"]["mean"], "p", v["perm_p"], "mid", v["gate_midpoint"],
              "pass", v["gate_pass_vs_rand"], v["gate_pass_effect"])
