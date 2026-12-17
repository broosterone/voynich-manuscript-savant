import sys, json, math
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, ALPHABET23, NgramLM, clean_line, read_cipher, read_truth_tokens, bigram_matrix
from keyclimb import KeyClimber

text = clean_line(open(DATA + "/latin_lm.txt").read())
lm = NgramLM(text, order=3)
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
T_lat, pi_lat = bigram_matrix(text, ALPHABET23, alpha=0.5)
kc = KeyClimber(lines_pieces, lm, ALPHABET23, order=3, dir_alpha=500.0, pi=pi_lat)
# true key: majority letter per (state, glyph)
from collections import Counter, defaultdict
votes = defaultdict(Counter)
for li, line in enumerate(lines_pieces):
    for ti, tok in enumerate(line):
        for j, g in enumerate(tok):
            st = "U" if len(tok) == 1 else ("P" if j == 0 else "S")
            votes[(st, g)][truth[li][ti][j]] += 1
for k, (st, g) in enumerate(kc.keys):
    kc.key[k] = idx[votes[(st, g)].most_common(1)[0][0]]
kc.refresh()
true_score = kc.total_score() + kc.prior_total()
print("true key score", round(true_score, 1))
rng = np.random.default_rng(0)
s = kc.climb(rng, sweeps=60)
print("climbed score", round(s, 1), "token acc?")
