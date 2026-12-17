import sys, json, csv
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, ALPHABET23, clean_line, bigram_matrix

C = np.load(DATA + "/diag_C.npy")
meta = json.load(open(DATA + "/diag_PS.json")); P, S = meta["P"], meta["S"]
rows = list(csv.DictReader(open(DATA + "/naibbe_tables.csv", encoding="utf-8-sig")))
tl = {"prefix": {}, "suffix": {}}
for r in rows:
    st, tab, L = r["code"].split("_")
    if st in tl: tl[st][r["glyphs"]] = L
T, pi = bigram_matrix(clean_line(open(DATA + "/latin_lm.txt").read()), ALPHABET23, alpha=0.5)

U, sv, Vt = np.linalg.svd(C, full_matrices=False)
print("top singular values", np.round(sv[:26], 1))
k = 23
E = U[:, :k] * sv[:k]   # row embedding (nP x k)
F = Vt[:k].T * sv[:k]   # col embedding (nS x k)

def purity(hard, table, items):
    from collections import Counter, defaultdict
    cl = defaultdict(Counter)
    for i, x in enumerate(hard): cl[x][tl[table][items[i]]] += 1
    tot = sum(sum(c.values()) for c in cl.values()); cor = sum(c.most_common(1)[0][1] for c in cl.values())
    return round(cor / tot, 3)

def kmeans(X, k, iters=100, seed=0):
    rng = np.random.default_rng(seed)
    centers = X[rng.choice(len(X), k, replace=False)]
    for _ in range(iters):
        D = ((X[:, None] - centers[None]) ** 2).sum(-1)
        hard = D.argmin(1)
        for j in range(k):
            if (hard == j).any(): centers[j] = X[hard == j].mean(0)
    return hard

for seed in range(3):
    print("seed", seed, "row purity", purity(kmeans(E, 23, seed=seed), "prefix", P),
          "col purity", purity(kmeans(F, 23, seed=seed), "suffix", S))
# how tight are homophones in the embedding?
from collections import defaultdict
grp = defaultdict(list)
for i, g in enumerate(P): grp[tl["prefix"][g]].append(i)
within = []
for a, idxs in grp.items():
    for i in idxs:
        for j in idxs:
            if i < j: within.append(np.linalg.norm(E[i] - E[j]))
rng = np.random.default_rng(0)
between = []
for _ in range(3000):
    i, j = rng.integers(len(P), size=2)
    if tl["prefix"][P[i]] != tl["prefix"][P[j]]:
        between.append(np.linalg.norm(E[i] - E[j]))
print("dist within", round(float(np.mean(within)), 1), "between", round(float(np.mean(between)), 1))
