import csv, sys, json
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, read_cipher, read_truth_tokens
from lexicon import LexiconEM

rows = list(csv.DictReader(open(DATA + "/naibbe_tables.csv", encoding="utf-8-sig")))
G = {"unigram": {}, "prefix": {}, "suffix": {}}
for r in rows:
    st, tab, L = r["code"].split("_")
    G[st].setdefault(L, set()).add(r["glyphs"])

def valid(tok, letters, seg):
    if len(seg) != len(letters):
        return False
    if len(letters) == 1:
        return seg[0] in G["unigram"].get(letters[0], set())
    a, b = letters
    return seg[0] in G["prefix"].get(a, set()) and seg[1] in G["suffix"].get(b, set())

lines = read_cipher(DATA + "/dev_cipher.txt")
truth = read_truth_tokens(DATA + "/dev_truth_tokens.json")
pairs = [(tok, letters) for lt, ltr in zip(lines, truth) for tok, letters in zip(lt, ltr)]
tokens = [p[0] for p in pairs]

for cap in [100, 130, 150, 180, 220]:
    model = LexiconEM(tokens, max_pieces=3000, cap=cap)
    for it in range(25):
        model.step()
    ok = sum(1 for tok, letters in pairs if valid(tok, letters, model.viterbi(tok)))
    print("cap", cap, "valid", round(ok / len(pairs), 4), "|U|", len(model.cU), "|P|", len(model.cP), "|S|", len(model.cS))
    json.dump(model.export(), open(DATA + f"/lexicon_cap{cap}.json", "w"))
