import sys, json, math
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, ALPHABET23, NgramLM, clean_line, read_cipher, read_truth_tokens, bigram_matrix, token_accuracy, char_accuracy
from keyclimb import KeyClimber
from pairmatch import PairMatcher

text = clean_line(open(DATA + "/latin_lm.txt").read())
lm = NgramLM(text, order=3)
T_lat, pi_lat = bigram_matrix(text, ALPHABET23, alpha=0.5)
lines = read_cipher(DATA + "/synth_cipher.txt")
truth = read_truth_tokens(DATA + "/synth_truth_tokens.json")
oracle = json.load(open(DATA + "/oracle_alts_synth.json"))
idx = {c: i for i, c in enumerate(ALPHABET23)}

lines_pieces = []
for li, line in enumerate(lines):
    out = []
    for ti, tok in enumerate(line):
        segs = oracle.get(tok + "|" + "".join(truth[li][ti]), [[tok]])
        out.append(tuple(segs[0]))
    lines_pieces.append(out)

# pair matrix
Pset, Sset = [], []
for line in lines_pieces:
    for tok in line:
        if len(tok) == 2:
            Pset.append(tok[0]); Sset.append(tok[1])
P = sorted(set(Pset)); S = sorted(set(Sset))
pidx = {g: i for i, g in enumerate(P)}; sidx = {g: i for i, g in enumerate(S)}
C = np.zeros((len(P), len(S)))
for p, s in zip(Pset, Sset): C[pidx[p], sidx[s]] += 1
pm = PairMatcher(C, T_lat, pi_lat, ALPHABET23)
best = pm.run(restarts=30, iters=15)
print("pair objective", round(best[0], 1))
a, b = best[1], best[2]

kc = KeyClimber(lines_pieces, lm, ALPHABET23, order=3, dir_alpha=500.0, pi=pi_lat)
from collections import Counter
cnt = Counter()
for line in lines_pieces:
    for tok in line:
        for j, g in enumerate(tok):
            st = "U" if len(tok) == 1 else ("P" if j == 0 else "S")
            cnt[(st, g)] += 1
lat = sorted(ALPHABET23, key=lambda c: -lm.counts[1].get(c, 0))
for st in "UPS":
    gs = sorted([g for (s2, g) in cnt if s2 == st], key=lambda g: -cnt[(st, g)])
    for j, g in enumerate(gs):
        kc.key[kc.keys.index((st, g))] = idx[lat[min(j // 6, len(lat)-1)]]
for i, g in enumerate(P): kc.key[kc.keys.index(("P", g))] = a[i]
for i, g in enumerate(S): kc.key[kc.keys.index(("S", g))] = b[i]
kc.refresh()

def accuracy(kc):
    dec = []
    for li, line in enumerate(lines_pieces):
        off = 0; toks = []
        for tok in line:
            toks.append("".join(kc.letters_lines[li][off:off+len(tok)]))
            off += len(tok)
        dec.append(toks)
    return token_accuracy(dec, truth), char_accuracy(dec, truth)

print("init accuracy", accuracy(kc))
print("init score", round(kc.total_score() + kc.prior_total(), 1), "prior", round(kc.prior_total(),1))
rng = np.random.default_rng(0)
bestkey, bestscore = kc.key.copy(), kc.total_score() + kc.prior_total()
cur = bestscore
for hop in range(6):
    kc.climb(rng, sweeps=60, T0=0.6, T1=0.02, swap_frac=0.9)
    sc = kc.total_score() + kc.prior_total()
    ta, ca = accuracy(kc)
    print("hop", hop, "score", round(sc, 1), "token", round(ta, 4), "char", round(ca, 4))
    if sc > bestscore:
        bestscore, bestkey = sc, kc.key.copy()
    # perturb
    for _ in range(30):
        k1, k2 = rng.integers(kc.nkeys, size=2)
        v1, v2 = kc.key[k1], kc.key[k2]
        kc.apply(k1, v2); kc.apply(k2, v1)
