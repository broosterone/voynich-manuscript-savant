"""Diagnostic: are homophone groups identifiable from the token-pair matrix?
Uses oracle segmentation on dev. Clusters suffix glyphs by column profiles
and checks purity against the true letters."""
import sys, json, csv
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, ALPHABET23, clean_line, read_cipher, read_truth_tokens, bigram_matrix

rows = list(csv.DictReader(open(DATA + "/naibbe_tables.csv", encoding="utf-8-sig")))
G = {"unigram": {}, "prefix": {}, "suffix": {}}
true_letter = {"unigram": {}, "prefix": {}, "suffix": {}}
for r in rows:
    st, tab, L = r["code"].split("_")
    G[st].setdefault(L, set()).add(r["glyphs"])
    true_letter[st].setdefault(r["glyphs"], set()).add(L)

lines = read_cipher(DATA + "/dev_cipher.txt")
truth = read_truth_tokens(DATA + "/dev_truth_tokens.json")

def oracle_alts(tok, letters):
    if len(letters) == 1:
        if tok in G["unigram"].get(letters[0], set()):
            return [tok]
    else:
        a, b = letters
        for i in range(1, len(tok)):
            if tok[:i] in G["prefix"].get(a, set()) and tok[i:] in G["suffix"].get(b, set()):
                return [tok[:i], tok[i:]]
    return None

pairs = []
for lt, ltr in zip(lines, truth):
    for tok, letters in zip(lt, ltr):
        seg = oracle_alts(tok, letters)
        if seg and len(seg) == 2:
            pairs.append((seg[0], seg[1]))
print("2-glyph tokens", len(pairs))
P = sorted(set(p for p, s in pairs)); S = sorted(set(s for p, s in pairs))
pidx = {g: i for i, g in enumerate(P)}; sidx = {g: i for i, g in enumerate(S)}
C = np.zeros((len(P), len(S)))
for p, s in pairs:
    C[pidx[p], sidx[s]] += 1
print("distinct P", len(P), "distinct S", len(S))

lm = clean_line(open(DATA + "/latin_lm.txt").read())
T, pi = bigram_matrix(lm, ALPHABET23, alpha=0.5)
T = np.array(T); pi = np.array(pi)

# alternating hard clustering of rows/cols
rng = np.random.default_rng(0)
# init suffix clusters by frequency rank matching to Latin unigram
cnt_s = C.sum(axis=0); cnt_p = C.sum(axis=1)
order_s = np.argsort(-cnt_s); order_p = np.argsort(-cnt_p)
lat = np.argsort(-pi)
mu_s = np.zeros((len(S), len(ALPHABET23)))
mu_p = np.zeros((len(P), len(ALPHABET23)))
for j, i in enumerate(order_s): mu_s[i, lat[min(j // 6, len(lat)-1)]] = 1
for j, i in enumerate(order_p): mu_p[i, lat[min(j // 6, len(lat)-1)]] = 1

def purity(hard, truth_sets, items):
    # for each cluster, majority true letter fraction
    from collections import defaultdict, Counter
    cl = defaultdict(Counter)
    for i, a in enumerate(hard):
        for L in truth_sets[items[i]]:
            cl[a][L] += 1
    tot = sum(sum(c.values()) for c in cl.values())
    corr = sum(c.most_common(1)[0][1] for c in cl.values())
    return corr / tot

for it in range(10):
    # classify prefix glyphs: row p ~ T[a,:] @ mu_s^T
    V = T @ mu_s.T   # 23 x nS
    V = V / (V.sum(axis=1, keepdims=True) + 1e-12)
    hard_p = np.zeros(len(P), dtype=int)
    for i in range(len(P)):
        r = C[i] / max(1e-9, C[i].sum())
        kl = np.array([np.sum(r * np.log((r + 1e-12) / (V[a] + 1e-12))) for a in range(23)])
        hard_p[i] = np.argmin(kl)
    mu_p = np.zeros_like(mu_p)
    mu_p[np.arange(len(P)), hard_p] = 1
    # classify suffix glyphs: col s ~ (mu_p^T diag(pi) T)[:, b]
    W = (np.diag(pi) @ mu_p.T).T @ T  # 23 x 23: W[b] = sum_a mu_p[a] pi[a] T[a]
    W = W / (W.sum(axis=0, keepdims=True) + 1e-12)
    hard_s = np.zeros(len(S), dtype=int)
    for j in range(len(S)):
        c = C[:, j] / max(1e-9, C[:, j].sum())
        kl = np.array([np.sum(c * np.log((c + 1e-12) / (W[:, b] + 1e-12))) for b in range(23)])
        hard_s[j] = np.argmin(kl)
    mu_s = np.zeros_like(mu_s)
    mu_s[np.arange(len(S)), hard_s] = 1
    if it in (0, 1, 4, 9):
        print("iter", it, "prefix purity", round(purity(hard_p, true_letter["prefix"], P), 3),
              "suffix purity", round(purity(hard_s, true_letter["suffix"], S), 3))
np.save(DATA + "/diag_C.npy", C)
json.dump({"P": P, "S": S}, open(DATA + "/diag_PS.json", "w"))
