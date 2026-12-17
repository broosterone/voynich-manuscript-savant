import sys, json, csv
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA

C = np.load(DATA + "/diag_C.npy")
meta = json.load(open(DATA + "/diag_PS.json"))
P, S = meta["P"], meta["S"]
rows = list(csv.DictReader(open(DATA + "/naibbe_tables.csv", encoding="utf-8-sig")))
true_letter = {"prefix": {}, "suffix": {}}
for r in rows:
    st, tab, L = r["code"].split("_")
    if st in true_letter:
        true_letter[st][r["glyphs"]] = L

from collections import Counter, defaultdict
def purity(hard, table, items):
    cl = defaultdict(Counter)
    for i, a in enumerate(hard):
        cl[a][table[items[i]]] += 1
    tot = sum(sum(c.values()) for c in cl.values())
    corr = sum(c.most_common(1)[0][1] for c in cl.values())
    used = len([c for c in cl.values() if sum(c.values()) > 0])
    sizes = sorted([sum(c.values()) for c in cl.values()])
    return corr / tot, used, sizes

def kmeans(X, k, iters=50, seed=0):
    rng = np.random.default_rng(seed)
    # init: k-means++ light
    centers = [X[rng.integers(len(X))]]
    for _ in range(1, k):
        d = np.min([((X - c) ** 2).sum(1) for c in centers], axis=0)
        centers.append(X[rng.choice(len(X), p=d / d.sum())])
    centers = np.array(centers)
    for it in range(iters):
        D = ((X[:, None, :] - centers[None]) ** 2).sum(-1)
        hard = D.argmin(1)
        for j in range(k):
            if (hard == j).any():
                centers[j] = X[hard == j].mean(0)
    return hard

# row-normalized rows and columns, cosine via L2
Rn = C / np.maximum(C.sum(1, keepdims=True), 1e-9)
Kn = C / np.maximum(C.sum(0, keepdims=True), 1e-9)
# sqrt transform to stabilize sparse multinomials
R = np.sqrt(Rn); K = np.sqrt(Kn)
for seed in [0]:
    hp = kmeans(R, 23, seed=seed)
    hs = kmeans(K, 23, seed=seed)
    print("kmeans rows:", purity(hp, true_letter["prefix"], P))
    print("kmeans cols:", purity(hs, true_letter["suffix"], S))
# also check: do homophones of the same letter have similar rows?
from collections import defaultdict
groups = defaultdict(list)
for i, g in enumerate(P):
    groups[true_letter["prefix"][g]].append(i)
sims_within, sims_between = [], []
Rn_full = Rn
for a, idxs in groups.items():
    for i in idxs:
        for j in idxs:
            if i < j: sims_within.append(Rn_full[i] @ Rn_full[j] / (np.linalg.norm(Rn_full[i]) * np.linalg.norm(Rn_full[j])))
# random between
rng = np.random.default_rng(0)
for _ in range(3000):
    i, j = rng.integers(len(P), size=2)
    if true_letter["prefix"][P[i]] != true_letter["prefix"][P[j]]:
        sims_between.append(Rn_full[i] @ Rn_full[j] / (np.linalg.norm(Rn_full[i]) * np.linalg.norm(Rn_full[j])))
print("cosine within-letter", round(float(np.mean(sims_within)), 3), "between", round(float(np.mean(sims_between)), 3))
