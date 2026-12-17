"""Oracle-location control: anchor K common Latin words at their TRUE
locations, then propagate with LM-driven EM.  Uses truth; control only.
"""
import argparse, json, re
from collections import Counter
from pathlib import Path

import numpy as np

from common import CharLM, load_tokens, load_truth, load_truth_tokens, evaluate, token_accuracy
import json as _json
from lexsolver import LexSolver, chunk_str, NC

DATA = Path(__file__).resolve().parent.parent / 'data'
CHUNK_INDEX = {chunk_str(k): k for k in range(NC)}


def build_lexicon(lm_text, K):
    words = re.findall(r'[a-z]+', lm_text.lower())
    return [w for w, _ in Counter(words).most_common(K)]


def segment_plaintext(letters, lexicon):
    """DP maximising letters covered by non-overlapping lexicon words."""
    n = len(letters)
    best = [0] * (n + 1)
    choice = [None] * (n + 1)
    for i in range(n):
        if best[i] > best[i + 1]:
            best[i + 1] = best[i]
            choice[i + 1] = None
        for w in lexicon:
            if letters.startswith(w, i) and best[i] + len(w) > best[i + len(w)]:
                best[i + len(w)] = best[i] + len(w)
                choice[i + len(w)] = (i, w)
    spans = []
    pos = n
    while pos > 0:
        c = choice[pos]
        if c is None:
            pos -= 1
        else:
            spans.append((c[0], pos, c[1]))
            pos = c[0]
    return spans[::-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--split', default='dev')
    ap.add_argument('--K', type=int, default=20)
    ap.add_argument('--restarts', type=int, default=2)
    ap.add_argument('--rounds', type=int, default=5)
    ap.add_argument('--alpha', type=float, default=0.5)
    ap.add_argument('--length-prior', type=float, default=0.5)
    args = ap.parse_args()
    lm_text = (DATA / 'latin_lm.txt').read_text()
    lm = CharLM(order=5); lm.train(lm_text.splitlines())
    lex = build_lexicon(lm_text, args.K)
    toks = load_tokens(DATA / f'{args.split}_cipher.txt')
    truth = load_truth(DATA / f'{args.split}_truth.txt')
    truth_tokens_lines = _json.loads((DATA / f'{args.split}_truth_tokens.json').read_text())
    truth_tokens = [x for line in truth_tokens_lines for x in line]
    solver = LexSolver(toks, lm, [], length_prior=args.length_prior)
    votes = {}; n_anchored = 0; n_span_letters = 0
    tpos = 0
    for line, tl in zip(toks, truth_tokens_lines):
        letters = ''.join(tl)
        offs = [0]
        for x in tl:
            offs.append(offs[-1] + len(x))
        for (i, j, w) in segment_plaintext(letters, lex):
            n_span_letters += j - i
            for k in range(len(line)):
                if offs[k] < j and offs[k + 1] > i:  # token overlaps the word span
                    votes.setdefault(line[k], Counter())[truth_tokens[tpos + k]] += 1
                    n_anchored += 1
        tpos += len(line)
    fixed = {}; conflicting = 0
    for t, c in votes.items():
        top, cnt = c.most_common(1)[0]
        if len(c) > 1 and cnt <= sum(c.values()) - cnt:
            conflicting += 1
            continue
        fixed[t] = CHUNK_INDEX[top]
    summary = {'K': args.K, 'lexicon': lex, 'anchored_tokens': n_anchored,
               'anchored_types': len(fixed), 'conflicting_types': conflicting,
               'total_tokens': sum(len(l) for l in toks), 'span_letters': n_span_letters}
    print(json.dumps(summary))
    res = solver.run(restarts=args.restarts, rounds=args.rounds, alpha=args.alpha, fixed=fixed)
    tok_letters = [chunk_str(c) for c in res['token_chunks']]
    acc = token_accuracy(tok_letters, truth_tokens)
    anchored_pos = set()
    tpos = 0
    for line in toks:
        for k in range(len(line)):
            if line[k] in fixed:
                anchored_pos.add(tpos + k)
        tpos += len(line)
    un_pos = [i for i in range(len(tok_letters)) if i not in anchored_pos]
    acc_un = sum(tok_letters[i] == truth_tokens[i] for i in un_pos) / max(1, len(un_pos))
    ev = evaluate(res['decoded'], truth)
    print(json.dumps({'token_accuracy_all': acc, 'token_accuracy_unanchored': acc_un,
                      'char_accuracy': ev['char_accuracy'], 'lm_score': res['score'],
                      'anchored_positions': len(anchored_pos), 'unanchored': len(un_pos)}, indent=2))


if __name__ == '__main__':
    main()
