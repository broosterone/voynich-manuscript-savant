"""Atom-level oracle: anchor atoms inside TRUE crib-word spans, propagate with C2 EM."""
import argparse, json, re, sys
from collections import Counter
from pathlib import Path

import numpy as np

from common import CharLM, load_tokens, load_truth, evaluate, token_accuracy, ALPHABET
from c2_solver import Solver
from oracle_crib import build_lexicon, segment_plaintext

DATA = Path(__file__).resolve().parent.parent / 'data'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--split', default='dev')
    ap.add_argument('--K', type=int, default=20)
    ap.add_argument('--merges', type=int, default=300)
    ap.add_argument('--restarts', type=int, default=2)
    ap.add_argument('--rounds', type=int, default=5)
    ap.add_argument('--alpha', type=float, default=0.2)
    args = ap.parse_args()
    lm_text = (DATA / 'latin_lm.txt').read_text()
    lm = CharLM(order=5); lm.train(lm_text.splitlines())
    lex = build_lexicon(lm_text, args.K)
    toks = load_tokens(DATA / f'{args.split}_cipher.txt')
    truth = load_truth(DATA / f'{args.split}_truth.txt')
    tt_lines = json.loads((DATA / f'{args.split}_truth_tokens.json').read_text())
    truth_tokens = [x for line in tt_lines for x in line]
    solver = Solver(toks, lm, merges=args.merges, seed=20261216)
    segs = solver.seg_tokens  # flat atom lists per token
    votes = {}; anchored_tok = 0
    tpos = 0
    for line, tl in zip(toks, tt_lines):
        letters = ''.join(tl)
        offs = [0]
        for x in tl:
            offs.append(offs[-1] + len(x))
        spans = segment_plaintext(letters, lex)
        for k, tok in enumerate(line):
            inside = any(i < offs[k+1] and j > offs[k] for (i, j, w) in spans)
            if not inside:
                continue
            anchored_tok += 1
            apos = 0
            for atom in segs[tpos + k]:
                ca, cb = apos, apos + len(atom)
                apos = cb
                lo = max(ca, 0); hi = min(cb, len(tl[k]))
                letters_in = tl[k][lo:hi]
                if not letters_in:
                    continue
                maj = Counter(letters_in).most_common(1)[0][0]
                votes.setdefault(atom, Counter())[maj] += 1
        tpos += len(line)
    fixed = {}
    for a, c in votes.items():
        top, cnt = c.most_common(1)[0]
        if cnt > sum(c.values()) - cnt:
            fixed[a] = ALPHABET.index(top)
    print(json.dumps({'anchored_tokens': anchored_tok, 'anchored_atoms': len(fixed), 'total_atoms': len(solver.vocab), 'lexicon': lex}))
    res = solver.run(restarts=args.restarts, rounds=args.rounds, alpha=args.alpha, reseg_rounds=0, fixed=fixed)
    tok_letters = res['token_letters']
    acc = token_accuracy(tok_letters, truth_tokens)
    ev = evaluate(res['decoded'], truth)
    tpos = 0; ok = n = 0
    for line in toks:
        for k in range(len(line)):
            if not any(a in fixed for a in segs[tpos + k]):
                n += 1; ok += int(tok_letters[tpos + k] == truth_tokens[tpos + k])
        tpos += len(line)
    print(json.dumps({'token_accuracy': acc, 'char_accuracy': ev['char_accuracy'], 'lm_score': res['score'], 'unanchored_token_acc': ok / max(1, n), 'unanchored_tokens': n}, indent=2))


if __name__ == '__main__':
    main()
