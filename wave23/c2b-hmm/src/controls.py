"""Reference controls for a calibration split: oracle key, random key,
frequency-matched key, evaluated on the fixed segmentation."""
import argparse, csv, json, math, sys
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import (DATA, ALPHABET23, NgramLM, char_accuracy, clean_line, read_cipher,
                    read_truth_tokens, token_accuracy, bigram_matrix)

def load_split(args):
    lines = read_cipher(args.cipher)
    truth = read_truth_tokens(args.truth_tokens)
    lex = json.load(open(args.lexicon))
    def norm(d):
        tot = sum(d.values()) or 1.0
        return {g: c / tot for g, c in d.items()}
    pu, pp, ps = norm(lex["U"]), norm(lex["P"]), norm(lex["S"])
    U, P, S = set(pu), set(pp), set(ps)
    pieces = []
    for line in lines:
        out = []
        for tok in line:
            cands = []
            if tok in U: cands.append(((tok,), math.log(pu[tok])))
            for i in range(1, len(tok)):
                g1, g2 = tok[:i], tok[i:]
                if g1 in P and g2 in S: cands.append(((g1, g2), math.log(pp[g1]) + math.log(ps[g2])))
            if not cands:
                best = None
                for i in range(1, len(tok)):
                    sc = math.log(pu.get(tok[:i], 1e-4)) + math.log(ps.get(tok[i:], 1e-4))
                    if best is None or sc > best[0]: best = (sc, (tok[:i], tok[i:]))
                out.append(best[1] if best else (tok,))
            else:
                out.append(max(cands, key=lambda x: x[1])[0])
        pieces.append(out)
    return lines, truth, pieces

def key_accuracy(pieces, truth, keyfn):
    dec = []
    for li, line in enumerate(pieces):
        off = 0; toks = []
        for tok in line:
            toks.append("".join(keyfn(li, off, tok)))
            off += len(tok)
        dec.append(toks)
    return token_accuracy(dec, truth), char_accuracy(dec, truth)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cipher", default=DATA + "/dev_cipher.txt")
    ap.add_argument("--truth-tokens", default=DATA + "/dev_truth_tokens.json")
    ap.add_argument("--lexicon", default=DATA + "/lexicon_cap150.json")
    args = ap.parse_args()
    lines, truth, pieces = load_split(args)
    # state of each position
    states = []
    for line in pieces:
        st_line = []
        for tok in line:
            for j in range(len(tok)):
                st_line.append("U" if len(tok) == 1 else ("P" if j == 0 else "S"))
        states.append(st_line)
    # oracle key: majority true letter per (state, glyph)
    votes = defaultdict(Counter)
    for li, line in enumerate(pieces):
        off = 0
        for ti, tok in enumerate(line):
            if len(tok) == len(truth[li][ti]):
                for j, g in enumerate(tok):
                    votes[(states[li][off + j], g)][truth[li][ti][j]] += 1
            off += len(tok)
    oracle = {k: v.most_common(1)[0][0] for k, v in votes.items()}
    # consistency of the oracle key with the votes
    agree = sum(c.most_common(1)[0][1] for c in votes.values()) / sum(sum(c.values()) for c in votes.values())
    print("oracle key vote agreement", round(agree, 4))
    for name, keyfn in [
        ("oracle", lambda li, off, tok: [oracle.get((states[li][off + j], g), "e") for j, g in enumerate(tok)]),
    ]:
        ta, ca = key_accuracy(pieces, truth, keyfn)
        print(name, "token", round(ta, 4), "char", round(ca, 4))
    # frequency key
    text = clean_line(open(DATA + "/latin_lm.txt").read())
    T, pi = bigram_matrix(text, ALPHABET23, alpha=0.5)
    cnt = Counter()
    for li, line in enumerate(pieces):
        off = 0
        for tok in line:
            for j, g in enumerate(tok):
                cnt[(states[li][off + j], g)] += 1
            off += len(tok)
    lat = sorted(range(23), key=lambda a: -pi[a])
    freqkey = {}
    for st in "UPS":
        gs = sorted([g for (s2, g) in cnt if s2 == st], key=lambda g: -cnt[(st, g)])
        for j, g in enumerate(gs):
            freqkey[(st, g)] = ALPHABET23[lat[min(j // 6, 22)]]
    ta, ca = key_accuracy(pieces, truth, lambda li, off, tok: [freqkey.get((states[li][off + j], g), "e") for j, g in enumerate(tok)])
    print("frequency token", round(ta, 4), "char", round(ca, 4))
    # random keys
    rng = np.random.default_rng(0)
    tacc, cacc = [], []
    for r in range(20):
        rk = {k: ALPHABET23[int(rng.integers(23))] for k in cnt}
        ta, ca = key_accuracy(pieces, truth, lambda li, off, tok: [rk.get((states[li][off + j], g), "e") for j, g in enumerate(tok)])
        tacc.append(ta); cacc.append(ca)
    print("random token", round(float(np.mean(tacc)), 4), "char", round(float(np.mean(cacc)), 4))

if __name__ == "__main__":
    main()
