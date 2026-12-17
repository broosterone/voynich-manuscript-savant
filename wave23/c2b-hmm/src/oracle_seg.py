"""Oracle segmentation alternatives (diagnostic only; uses the tables+truth).
For every token, list the segmentations that are consistent with the true
letters under the published Naibbe tables."""
import csv, json, sys
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import DATA, read_cipher, read_truth_tokens

rows = list(csv.DictReader(open(DATA + "/naibbe_tables.csv", encoding="utf-8-sig")))
G = {"unigram": {}, "prefix": {}, "suffix": {}}
for r in rows:
    st, tab, L = r["code"].split("_")
    G[st].setdefault(L, set()).add(r["glyphs"])

def oracle_alts(tok, letters):
    out = []
    if len(letters) == 1:
        if tok in G["unigram"].get(letters[0], set()):
            out.append([tok])
    else:
        a, b = letters
        for i in range(1, len(tok)):
            if tok[:i] in G["prefix"].get(a, set()) and tok[i:] in G["suffix"].get(b, set()):
                out.append([tok[:i], tok[i:]])
    return out

def main(cipher, truth_json, out):
    lines = read_cipher(cipher)
    truth = read_truth_tokens(truth_json)
    alts = {}
    n = miss = 0
    multi = 0
    for line_toks, line_truth in zip(lines, truth):
        for tok, letters in zip(line_toks, line_truth):
            n += 1
            o = oracle_alts(tok, letters)
            if not o:
                miss += 1
                o = [[tok]]
            if len(o) > 1:
                multi += 1
            key = tok + "|" + "".join(letters)
            alts[key] = o
    json.dump(alts, open(out, "w"))
    print("tokens", n, "missing", miss, "multi", multi)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
