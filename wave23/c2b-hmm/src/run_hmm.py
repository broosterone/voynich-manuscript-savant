"""Run the bigram-HMM solver on a calibration split and evaluate."""
import argparse, json, math, sys
import numpy as np
sys.path.insert(0, "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/src")
from common import (DATA, ALPHABET23, NgramLM, bigram_matrix, char_accuracy, clean_line,
                    read_cipher, read_truth_tokens, token_accuracy)
from hmm import HMMSolver

def load_lm(order=3):
    text = clean_line(open(DATA + "/latin_lm.txt").read())
    return text, NgramLM(text, order=order)

def alt_lines_oracle(lines, truth, oracle):
    out = []
    for line_toks, line_truth in zip(lines, truth):
        line = []
        for tok, letters in zip(line_toks, line_truth):
            key = tok + "|" + "".join(letters)
            segs = oracle.get(key, [[tok]])
            line.append([(tuple(s), 0.0) for s in segs])
        out.append(line)
    return out

def alt_lines_lexicon(lines, lex):
    # lex: {"U": {g: count}, "P": ..., "S": ...} counts; normalise to probabilities
    def norm(d):
        tot = sum(d.values()) or 1.0
        return {g: c / tot for g, c in d.items()}
    pu, pp, ps = norm(lex["U"]), norm(lex["P"]), norm(lex["S"])
    U, P, S = set(pu), set(pp), set(ps)
    out = []
    for line_toks in lines:
        line = []
        for tok in line_toks:
            alts = []
            if tok in U:
                alts.append(((tok,), math.log(pu[tok])))
            for i in range(1, len(tok)):
                g1, g2 = tok[:i], tok[i:]
                if g1 in P and g2 in S:
                    alts.append(((g1, g2), math.log(pp[g1]) + math.log(ps[g2])))
            if not alts:
                alts = [((tok,), -12.0)]
            alts.sort(key=lambda x: -x[1])
            line.append(alts[:8])
        out.append(line)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cipher", default=DATA + "/dev_cipher.txt")
    ap.add_argument("--truth", default=DATA + "/dev_truth.txt")
    ap.add_argument("--truth-tokens", default=DATA + "/dev_truth_tokens.json")
    ap.add_argument("--alts", default=DATA + "/oracle_alts_dev.json")
    ap.add_argument("--alt-mode", default="oracle", choices=["oracle", "lexicon"])
    ap.add_argument("--restarts", type=int, default=4)
    ap.add_argument("--rounds", type=int, default=12)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--beta0", type=float, default=0.5)
    ap.add_argument("--beta1", type=float, default=4.0)
    ap.add_argument("--prior", type=float, default=0.3)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    lines = read_cipher(args.cipher)
    truth = read_truth_tokens(args.truth_tokens)
    lm_text, trim = load_lm(3)
    T, pi = bigram_matrix(lm_text, ALPHABET23, alpha=0.5)

    if args.alt_mode == "oracle":
        oracle = json.load(open(args.alts))
        alt_lines = alt_lines_oracle(lines, truth, oracle)
    else:
        lex = json.load(open(args.alts))
        alt_lines = alt_lines_lexicon(lines, lex)

    # glyph frequency counts for the frequency init
    uni, pre, suf = {}, {}, {}
    for line in alt_lines:
        for alts in line:
            for seg, _ in alts:
                if len(seg) == 1:
                    uni[seg[0]] = uni.get(seg[0], 0) + 1
                else:
                    pre[seg[0]] = pre.get(seg[0], 0) + 1
                    suf[seg[1]] = suf.get(seg[1], 0) + 1

    rng = np.random.default_rng(args.seed)
    best = None
    results = []
    for r in range(args.restarts):
        solver = HMMSolver(lines, alt_lines, T, pi, ALPHABET23, prior=args.prior)
        if r == 0:
            solver.init_frequency(uni, pre, suf)
            init = "frequency"
        else:
            solver.init_random(rng, sharp=2.0)
            init = "random"
        hist = solver.run(rounds=args.rounds, beta0=args.beta0, beta1=args.beta1)
        dec = solver.decode()
        tok = token_accuracy(dec, truth)
        cha = char_accuracy(dec, truth)
        lm_score = sum(trim.score("".join(t)) for t in dec)
        results.append({"restart": r, "init": init, "ll": hist[-1], "token_acc": tok,
                        "char_acc": cha, "lm_score": lm_score})
        print(json.dumps(results[-1]))
        key = (lm_score,)
        if best is None or lm_score > best[0]:
            best = (lm_score, dec, solver)
    print("BEST by LM score: token", round(token_accuracy(best[1], truth), 4),
          "char", round(char_accuracy(best[1], truth), 4))
    if args.out:
        json.dump(results, open(args.out, "w"), indent=1)

if __name__ == "__main__":
    main()
