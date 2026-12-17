#!/usr/bin/env python3
"""Development-only: equal-size homophone-group initialisation test."""
import json, random, sys
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from solver import CharLM, Solver, ALPHABET, A
from diagnose import load_glyph_sets, true_split

data = ROOT / "data"
tokens_by_line = [l.split() for l in (data / "dev_cipher.txt").read_text().splitlines() if l.strip()]
truth_tokens = [x for line in json.loads((data / "dev_truth_tokens.json").read_text()) for x in line]
by = load_glyph_sets()
seg_true = []
for tok, letters in zip([t for line in tokens_by_line for t in line], truth_tokens):
    sp = true_split(tok, letters, by)
    seg_true.append(sp if sp else [tok])

lm = CharLM(5)
lm.train((data / "latin_lm.txt").read_text().splitlines())


class FixedSegSolver(Solver):
    def __init__(self, tokens_by_line, lm, seg_tokens, seed=0):
        self.tokens_by_line = tokens_by_line
        self.lm = lm
        self.T = lm.trigram_tensor()
        self.seed = seed
        vocab = {}
        for seq in seg_tokens:
            for a in seq:
                if a not in vocab:
                    vocab[a] = len(vocab)
        self.vocab = vocab
        self.seg_tokens = seg_tokens


solver = FixedSegSolver(tokens_by_line, lm, seg_true, seed=1)
af = solver.atom_freq()
lf = solver.latin_freq()
order = sorted(af, key=lambda a: (-af[a], a))
letters = sorted(ALPHABET, key=lambda c: (-lf[c], c))
n = len(order)
print("atoms", n, "letters", letters)

def eval_q(q, tag):
    # token accuracy with a full LM decode
    qq = q
    for _ in range(1):
        qq, decoded, token_letters = solver.em_round(qq, 0.2)
    acc = sum(a == b for a, b in zip(token_letters, truth_tokens)) / len(truth_tokens)
    text = "".join(ALPHABET[l] for line in decoded for l in line)
    print(f"{tag}: lm={lm.score(text):.0f} token_acc={acc:.3f}", flush=True)
    return qq

# equal-size groups, ordered by frequency
q = {}
group = n // 26
for rank, a in enumerate(order):
    li = min(rank // max(1, group), 25)
    p = np.full(A, 0.2 / A)
    p[li] += 0.8
    q[a] = p / p.sum()
q1 = q
for r in range(10):
    q1, decoded, tl = solver.em_round(q1, 0.2)
acc = sum(a == b for a, b in zip(tl, truth_tokens)) / len(truth_tokens)
text = "".join(ALPHABET[l] for line in decoded for l in line)
print(f"equal-group init after 10 rounds: lm={lm.score(text):.0f} token_acc={acc:.3f}")

# pure frequency partition without LM (no EM): decode each atom to its group letter
q2 = {a: np.eye(A)[min(rank // max(1, group), 25)] for rank, a in enumerate(order)}
ok = 0
pos = 0
for seq, truth in zip(seg_true, truth_tokens):
    dec = "".join(ALPHABET[int(np.argmax(q2[a]))] for a in seq)
    ok += int(dec == truth)
print("pure frequency partition token acc:", ok / len(truth_tokens))
