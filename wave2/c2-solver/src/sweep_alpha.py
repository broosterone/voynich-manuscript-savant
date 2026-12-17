#!/usr/bin/env python3
"""Development-only: sweep EM smoothing alpha on true segmentation."""
import csv, json, random, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from solver import CharLM, Solver, ALPHABET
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
q_freq = solver.init_q_freq()
for alpha in (0.02, 0.1, 0.3, 0.6):
    for temp in (0.1, 0.5):
        rng = random.Random(7)
        q = solver.init_q_freq(temperature=temp)
        for r in range(15):
            q, decoded, token_letters = solver.em_round(q, alpha)
        acc = sum(a == b for a, b in zip(token_letters, truth_tokens)) / len(truth_tokens)
        text = "".join(ALPHABET[l] for line in decoded for l in line)
        print(f"alpha={alpha} temp={temp}: lm={lm.score(text):.0f} token_acc={acc:.3f}", flush=True)
