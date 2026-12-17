"""Diagnostic: how valid is the Viterbi lexicon segmentation vs the truth?
Uses the published Naibbe tables (never used by the solver)."""
import csv, json, sys
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, read_cipher, read_truth_tokens, read_truth_lines
from lexicon import LexiconEM

rows = list(csv.DictReader(open(DATA + "/naibbe_tables.csv", encoding="utf-8-sig")))
G = {"unigram": {}, "prefix": {}, "suffix": {}}
for r in rows:
    st, tab, L = r["code"].split("_")
    G[st].setdefault(L, set()).add(r["glyphs"])

def valid(tok, letters):
    if len(letters) == 1:
        return tok in G["unigram"].get(letters[0], set())
    a, b = letters
    L = len(tok)
    for i in range(1, L):
        if tok[:i] in G["prefix"].get(a, set()) and tok[i:] in G["suffix"].get(b, set()):
            return True
    return False

lines = read_cipher(DATA + "/dev_cipher.txt")
truth = read_truth_tokens(DATA + "/dev_truth_tokens.json")
tokens = [t for l in lines for t in l]
model = LexiconEM(tokens)
for it in range(30):
    model.step()
n = ok = 0
bad = []
for line_toks, line_truth in zip(lines, truth):
    for tok, letters in zip(line_toks, line_truth):
        seg = model.viterbi(tok)
        n += 1
        if valid(tok, letters) and len(seg) == len(letters):
            ok += 1
        else:
            bad.append((tok, letters, seg))
print("valid+viterbi count-match:", ok, "/", n, "=", round(ok/n, 4))
for b in bad[:15]:
    print(b)
