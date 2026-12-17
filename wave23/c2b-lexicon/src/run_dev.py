"""Development driver: lexicon-crib EM on the dev split."""
import argparse, json, re, sys, time
from pathlib import Path

import numpy as np

from common import CharLM, load_tokens, load_truth, load_truth_tokens, evaluate, token_accuracy
from lexsolver import LexSolver, chunk_str

DATA = Path(__file__).resolve().parent.parent / 'data'


def build_lexicon(lm_text, K):
    words = re.findall(r'[a-z]+', lm_text.lower())
    from collections import Counter
    c = Counter(words)
    return [w for w, _ in c.most_common(K)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cipher', default=str(DATA / 'dev_cipher.txt'))
    ap.add_argument('--truth', default=str(DATA / 'dev_truth.txt'))
    ap.add_argument('--truth-tokens', default=str(DATA / 'dev_truth_tokens.json'))
    ap.add_argument('--lm', default=str(DATA / 'latin_lm.txt'))
    ap.add_argument('--K', type=int, default=20)
    ap.add_argument('--restarts', type=int, default=2)
    ap.add_argument('--rounds', type=int, default=5)
    ap.add_argument('--lam', type=float, default=0.5)
    ap.add_argument('--alpha', type=float, default=0.5)
    ap.add_argument('--length-prior', type=float, default=0.5)
    ap.add_argument('--max-lines', type=int, default=0)
    ap.add_argument('--seed', type=int, default=20261216)
    args = ap.parse_args()
    t0 = time.time()
    lm_text = Path(args.lm).read_text(encoding='utf-8')
    lm = CharLM(order=5); lm.train(lm_text.splitlines())
    lex = build_lexicon(lm_text, args.K)
    print('lexicon:', lex)
    toks = load_tokens(args.cipher)
    truth = load_truth(args.truth)
    truth_tokens = load_truth_tokens(args.truth_tokens)
    if args.max_lines:
        toks = toks[:args.max_lines]; truth = truth[:args.max_lines]
        # truth_tokens is flat; recompute flat length
        n = sum(len(l) for l in toks)
        truth_tokens = truth_tokens[:n]
    solver = LexSolver(toks, lm, lex, length_prior=args.length_prior)
    res = solver.run(restarts=args.restarts, rounds=args.rounds, lam=args.lam,
                     alpha=args.alpha, seed=args.seed, verbose=True)
    # token letters in corpus order
    tok_letters = [chunk_str(c) for c in res['token_chunks']]
    acc = token_accuracy(tok_letters, truth_tokens)
    ev = evaluate(res['decoded'], truth)
    print(json.dumps({'lm_score': res['score'], 'restart': res['restart'],
                      'token_accuracy': acc, **ev, 'seconds': time.time() - t0}, indent=2))


if __name__ == '__main__':
    main()
