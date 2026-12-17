import sys, json, csv
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, ALPHABET23, clean_line, bigram_matrix
from pairmatch import PairMatcher

C = np.load(DATA + "/diag_C.npy")
T, pi = bigram_matrix(clean_line(open(DATA + "/latin_lm.txt").read()), ALPHABET23, alpha=0.5)
T = np.array(T); pi = np.array(pi)
meta = json.load(open(DATA + "/diag_PS.json")); P, S = meta["P"], meta["S"]
rows = list(csv.DictReader(open(DATA + "/naibbe_tables.csv", encoding="utf-8-sig")))
tl = {"prefix": {}, "suffix": {}}
for r in rows:
    st, tab, L = r["code"].split("_")
    if st in tl: tl[st][r["glyphs"]] = L
L = 23
lt = {c:i for i,c in enumerate(ALPHABET23)}
at = np.array([lt[tl["prefix"][g]] for g in P]); bt = np.array([lt[tl["suffix"][g]] for g in S])

def purity(hard, table):
    items = P if table == "prefix" else S
    from collections import Counter, defaultdict
    cl = defaultdict(Counter)
    for i, x in enumerate(hard): cl[x][tl[table][items[i]]] += 1
    tot = sum(sum(c.values()) for c in cl.values()); cor = sum(c.most_common(1)[0][1] for c in cl.values())
    return cor/tot

logT = np.log(T + 1e-12); logpi = np.log(pi + 1e-12)
nP, nS = C.shape

def soft_run(seed, rounds=40, temp0=3.0, temp1=0.3):
    rng = np.random.default_rng(seed)
    mu_s = rng.random((nS, L)) ** 2
    mu_s /= mu_s.sum(1, keepdims=True)
    mu_p = rng.random((nP, L)) ** 2
    mu_p /= mu_p.sum(1, keepdims=True)
    for r in range(rounds):
        tau = temp0 + (temp1 - temp0) * r / (rounds - 1)
        # log V[a,s] = log sum_b T[a,b] mu_s[s,b]
        Vs = np.exp(logT[None, :, :] + np.log(mu_s + 1e-300)[:, None, :]).sum(axis=2)  # nS x L
        logVs = np.log(Vs + 1e-300)
        score = C @ logVs + C.sum(1, keepdims=True) * logpi[None, :]  # nP x L
        logmu_p = score / tau
        logmu_p -= logmu_p.max(1, keepdims=True)
        mu_p = np.exp(logmu_p); mu_p /= mu_p.sum(1, keepdims=True)
        Wmat = pi[:, None] * T  # L x L : pi[a] T[a,b]
        Wb = (mu_p @ Wmat).T    # [b, p] = sum_a mu_p[p,a] pi[a] T[a,b]
        Wb = Wb / (Wb.sum(1, keepdims=True) + 1e-300)
        logW = np.log(Wb.T + 1e-300)  # [p, b]
        score2 = C.T @ logW  # nS x L
        logmu_s = score2 / tau
        logmu_s -= logmu_s.max(1, keepdims=True)
        mu_s = np.exp(logmu_s); mu_s /= mu_s.sum(1, keepdims=True)
    return mu_p.argmax(1), mu_s.argmax(1)

best = None
for seed in range(8):
    a, b = soft_run(seed)
    # objective with hard assignments
    pm = PairMatcher(C, T, pi, ALPHABET23)
    Lv = pm.objective(a, b)
    if best is None or Lv > best[0]:
        best = (Lv, a, b, seed)
print("soft best L", round(best[0],1), "seed", best[3], "purity", round(purity(best[1],"prefix"),3), round(purity(best[2],"suffix"),3))
