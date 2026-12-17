#!/usr/bin/env python3
"""Development-only diagnostic (NOT part of the solver).

Uses ground truth to separate the two sub-problems:
  A. true glyph segmentation + EM-learned mapping  -> isolates mapping quality
  B. BPE segmentation + oracle mapping             -> isolates segmentation quality

The true glyph split of a token is recovered from the published tables and
the known 1-2 letter plaintext of each token.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from solver import CharLM, Solver, viterbi_line, ALPHABET, A  # noqa: E402

WAVE1 = Path("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave1/c1-naibbe")


def load_glyph_sets():
    rows = list(csv.DictReader(open(WAVE1 / "data" / "naibbe_tables.csv", encoding="utf-8-sig")))
    by = defaultdict(lambda: defaultdict(set))  # letter -> state -> set(glyphs)
    for r in rows:
        state, table, letter = r["code"].split("_", 2)
        by[letter][state].add(r["glyphs"])
    return by


def true_split(token, letters, by):
    """Return list of glyph strings for a token whose truth letters are known."""
    if len(letters) == 1:
        return [token] if token in by[letters[0]]["unigram"] else None
    if len(letters) == 2:
        L1, L2 = letters
        for i in range(1, len(token)):
            if token[:i] in by[L1]["prefix"] and token[i:] in by[L2]["suffix"]:
                return [token[:i], token[i:]]
        return None
    return None


def main():
    data = ROOT / "data"
    tokens_by_line = [l.split() for l in (data / "dev_cipher.txt").read_text().splitlines() if l.strip()]
    truth_tokens = [x for line in json.loads((data / "dev_truth_tokens.json").read_text()) for x in line]
    by = load_glyph_sets()

    plain = (data / "latin_plain.txt").read_text()
    lm = CharLM(5)
    lm.train((data / "latin_lm.txt").read_text().splitlines())

    # ---- true segmentation -------------------------------------------
    seg_true = []
    unresolved = 0
    for tok, letters in zip([t for line in tokens_by_line for t in line], truth_tokens):
        sp = true_split(tok, letters, by)
        if sp is None:
            unresolved += 1
            sp = [tok]
        seg_true.append(sp)
    print("tokens:", len(seg_true), "unresolved true splits:", unresolved,
          "distinct true atoms:", len(set(a for seq in seg_true for a in seq)))

    # ---- A: true segmentation, EM mapping -----------------------------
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
    from collections import defaultdict as dd
    q = solver.init_q_freq()
    import random
    rng = random.Random(1)
    best = None
    for restart in range(4):
        qq = q if restart == 0 else solver.init_q_random(rng, 1.0)
        for _ in range(12):
            qq, decoded, token_letters = solver.em_round(qq, 0.2)
        text = "".join(ALPHABET[l] for line in decoded for l in line)
        sc = lm.score(text)
        acc = sum(a == b for a, b in zip(token_letters, truth_tokens)) / len(truth_tokens)
        if best is None or sc > best[0]:
            best = (sc, acc)
        print(f"A restart {restart}: lm_score {sc:.0f} token_acc {acc:.3f}")
    print("A (true segmentation + EM mapping) best:", best)


if __name__ == "__main__":
    main()
