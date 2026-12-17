"""Run the annealed key climber on a calibration split."""
import argparse, json, math, sys
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import (DATA, ALPHABET23, NgramLM, char_accuracy, clean_line, read_cipher,
                    read_truth_tokens, token_accuracy)
from keyclimb import KeyClimber

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cipher", default=DATA + "/synth_cipher.txt")
    ap.add_argument("--truth-tokens", default=DATA + "/synth_truth_tokens.json")
    ap.add_argument("--lexicon", default=DATA + "/synth_lexicon.json")
    ap.add_argument("--seg-mode", default="lexicon", choices=["lexicon", "oracle"])
    ap.add_argument("--oracle", default=DATA + "/oracle_alts_synth.json")
    ap.add_argument("--lm-order", type=int, default=3)
    ap.add_argument("--restarts", type=int, default=3)
    ap.add_argument("--sweeps", type=int, default=60)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--dir-alpha", type=float, default=500.0)
    ap.add_argument("--swap-frac", type=float, default=0.5)
    ap.add_argument("--chi2-weight", type=float, default=0.0)
    ap.add_argument("--T0", type=float, default=2.0)
    ap.add_argument("--T1", type=float, default=0.05)
    args = ap.parse_args()

    text = clean_line(open(DATA + "/latin_lm.txt").read())
    lm = NgramLM(text, order=args.lm_order)
    lines = read_cipher(args.cipher)
    truth = read_truth_tokens(args.truth_tokens)
    lex = json.load(open(args.lexicon))

    def norm(d):
        tot = sum(d.values()) or 1.0
        return {g: c / tot for g, c in d.items()}
    pu, pp, ps = norm(lex["U"]), norm(lex["P"]), norm(lex["S"])
    U, P, S = set(pu), set(pp), set(ps)

    oracle = json.load(open(args.oracle)) if args.seg_mode == "oracle" else None
    lines_pieces = []
    for li, line in enumerate(lines):
        out = []
        for ti, tok in enumerate(line):
            if oracle is not None:
                letters = truth[li][ti]
                segs = oracle.get(tok + "|" + "".join(letters), [[tok]])
                out.append(tuple(segs[0]))
                continue
            cands = []
            if tok in U:
                cands.append(((tok,), math.log(pu[tok])))
            for i in range(1, len(tok)):
                g1, g2 = tok[:i], tok[i:]
                if g1 in P and g2 in S:
                    cands.append(((g1, g2), math.log(pp[g1]) + math.log(ps[g2])))
            if not cands:
                # fallback: split at the most probable point using any pieces
                best = None
                for i in range(1, len(tok)):
                    g1, g2 = tok[:i], tok[i:]
                    sc = math.log(pu.get(g1, 1e-4)) + math.log(ps.get(g2, 1e-4))
                    if best is None or sc > best[0]:
                        best = (sc, (g1, g2))
                if best is None:
                    out.append((tok,))
                else:
                    out.append(best[1])
            else:
                out.append(max(cands, key=lambda x: x[1])[0])
        lines_pieces.append(out)

    rng = np.random.default_rng(args.seed)
    best = None
    for r in range(args.restarts):
        from common import bigram_matrix
        T_lat, pi_lat = bigram_matrix(text, ALPHABET23, alpha=0.5)
        kc = KeyClimber(lines_pieces, lm, ALPHABET23, order=args.lm_order, dir_alpha=args.dir_alpha, pi=pi_lat, chi2_weight=args.chi2_weight)
        # init: frequency matching of glyphs to Latin unigram
        from collections import Counter
        cnt = Counter()
        for line in lines_pieces:
            for tok in line:
                for j, g in enumerate(tok):
                    st = "U" if len(tok) == 1 else ("P" if j == 0 else "S")
                    cnt[(st, g)] += 1
        idx = {c: i for i, c in enumerate(ALPHABET23)}
        uni = Counter()
        for (st, g), c in cnt.items():
            uni[st] += c
        lat = sorted(ALPHABET23, key=lambda c: -lm.counts[1].get(c, 0))
        for st in "UPS":
            gs = sorted([g for (s2, g) in cnt if s2 == st], key=lambda g: -cnt[(st, g)])
            for j, g in enumerate(gs):
                kc.key[kc.keys.index((st, g))] = idx[lat[min(j // 6, len(lat) - 1)]] if st == "U" else idx[lat[min(j // 6, len(lat) - 1)]]
        if r > 0:
            kc.key = rng.permutation(kc.key)
        kc.refresh()
        s = kc.climb(rng, sweeps=args.sweeps, T0=args.T0, T1=args.T1, swap_frac=args.swap_frac)
        dec = [[ "".join(kc.letters_lines[li][sum(len(t) for t in line[:j]):sum(len(t) for t in line[:j+1])]) for j in range(len(line))] for li, line in enumerate(lines_pieces)]
        tok_acc = token_accuracy(dec, truth)
        cha_acc = char_accuracy(dec, truth)
        print(json.dumps({"restart": r, "score": s, "token_acc": tok_acc, "char_acc": cha_acc}))
        if best is None or s > best[0]:
            best = (s, tok_acc, cha_acc)
    print("BEST", best)

if __name__ == "__main__":
    main()
