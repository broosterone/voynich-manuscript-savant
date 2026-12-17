"""Iterated segmentation + key attack.

Round 0: Viterbi segmentation from the unigram-LM lexicon EM, then the
annealed key search. Later rounds: re-segment every token with the current
key (choose the alternative that maximises the plaintext LM score in
context), rebuild the key, re-run the search initialised from the previous
key. No truth is used.
"""
import argparse, json, math, sys
from collections import Counter
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import (DATA, ALPHABET23, NgramLM, char_accuracy, clean_line, read_cipher,
                    read_truth_tokens, token_accuracy)
from keyclimb import KeyClimber

def load_lexicon(path):
    lex = json.load(open(path))
    def norm(d):
        tot = sum(d.values()) or 1.0
        return {g: c / tot for g, c in d.items()}
    return norm(lex["U"]), norm(lex["P"]), norm(lex["S"])

def alternatives(tok, pu, pp, ps):
    alts = []
    if tok in pu: alts.append(((tok,), math.log(pu[tok])))
    for i in range(1, len(tok)):
        g1, g2 = tok[:i], tok[i:]
        if g1 in pp and g2 in ps:
            alts.append(((g1, g2), math.log(pp[g1]) + math.log(ps[g2])))
    if not alts:
        best = None
        for i in range(1, len(tok)):
            sc = math.log(pu.get(tok[:i], 1e-4)) + math.log(ps.get(tok[i:], 1e-4))
            if best is None or sc > best[0]: best = (sc, (tok[:i], tok[i:]))
        alts = [(best[1], best[0])] if best else [((tok,), -12.0)]
    alts.sort(key=lambda x: -x[1])
    return alts[:8]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cipher", default=DATA + "/synth_cipher.txt")
    ap.add_argument("--truth-tokens", default=DATA + "/synth_truth_tokens.json")
    ap.add_argument("--lexicon", default=DATA + "/synth_lexicon.json")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--sweeps", type=int, default=80)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--tag", default="synth")
    args = ap.parse_args()

    text = clean_line(open(DATA + "/latin_lm.txt").read())
    lm = NgramLM(text, order=3)
    lines = read_cipher(args.cipher)
    truth = read_truth_tokens(args.truth_tokens)
    pu, pp, ps = load_lexicon(args.lexicon)
    rng = np.random.default_rng(args.seed)
    lat = sorted(ALPHABET23, key=lambda c: -lm.counts[1].get(c, 0))

    # per-token alternative lists
    alts = [[alternatives(tok, pu, pp, ps) for tok in line] for line in lines]
    pieces = [[a[0][0] for a in line] for line in alts]
    key_prev = None
    for rnd in range(args.rounds):
        kc = KeyClimber(pieces, lm, ALPHABET23, order=3)
        if key_prev is None:
            cnt = Counter()
            for line in pieces:
                for tok in line:
                    for j, g in enumerate(tok):
                        st = "U" if len(tok) == 1 else ("P" if j == 0 else "S")
                        cnt[(st, g)] += 1
            for st in "UPS":
                gs = sorted([g for (s2, g) in cnt if s2 == st], key=lambda g: -cnt[(st, g)])
                for j, g in enumerate(gs):
                    if (st, g) in kc.keys:
                        kc.key[kc.keys.index((st, g))] = ALPHABET23.index(lat[min(j // 6, 22)])
        else:
            for k, kk in enumerate(kc.keys):
                if kk in key_prev:
                    kc.key[k] = key_prev[kk]
        kc.refresh()
        sc = kc.climb(rng, sweeps=args.sweeps, T0=0.5, T1=0.01, swap_frac=1.0)
        key_prev = {kk: int(kc.key[k]) for k, kk in enumerate(kc.keys)}
        # decode + evaluate
        dec = []
        for li, line in enumerate(pieces):
            off = 0; toks = []
            for tok in line:
                toks.append("".join(kc.letters_lines[li][off:off + len(tok)]))
                off += len(tok)
            dec.append(toks)
        print(json.dumps({"round": rnd, "score": round(sc, 1),
                          "token_acc": token_accuracy(dec, truth),
                          "char_acc": char_accuracy(dec, truth)}))
        # re-segment with the current key: choose the alternative whose letters
        # maximise the plaintext LM score in context
        new_pieces = []
        for li, line in enumerate(pieces):
            ctx = ""
            new_line = []
            for ti, tok in enumerate(line):
                best = None
                for seg, lp in alts[li][ti]:
                    letters = ""
                    for j, g in enumerate(seg):
                        st = "U" if len(seg) == 1 else ("P" if j == 0 else "S")
                        letters += ALPHABET23[key_prev[(st, g)]] if (st, g) in key_prev else "e"
                    c = ctx[-2:]
                    sc2 = 0.0
                    for ch in letters:
                        sc2 += lm.logp(ch, c)
                        c = (c + ch)[-2:]
                    sc2 += lp
                    if best is None or sc2 > best[0]:
                        best = (sc2, seg, letters)
                new_line.append(best[1] if best else tok)
                ctx += best[2] if best else ""
            new_pieces.append(new_line)
        pieces = new_pieces
    json.dump({"pieces": [["".join(p) for p in line] for line in pieces]},
              open(DATA + f"/results/iterate_{args.tag}.json", "w"))

if __name__ == "__main__":
    main()
