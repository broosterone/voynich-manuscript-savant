#!/usr/bin/env python3
"""Controls for the C2 calibration (same held-out setup as the pre-registration).

1. random mapping: each atom gets a random letter, same BPE segmentation.
2. marginal-frequency mapping: atoms assigned letters by frequency rank only,
   no language model.
3. segmentation diagnostic on dev: precision/recall of BPE atom boundaries
   against the true Naibbe glyph boundaries.
"""
import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from solver import CharLM, Solver, ALPHABET, levenshtein_counts  # noqa: E402

DATA = ROOT / "data"
WAVE1 = Path("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave1/c1-naibbe")


def eval_mapping(seg_tokens, tokens_by_line, q_arg, truth_lines, truth_tokens):
    decoded_lines = []
    token_letters = []
    idx = 0
    for line in tokens_by_line:
        letters = []
        for _tok in line:
            seq = seg_tokens[idx]
            idx += 1
            dec = "".join(ALPHABET[q_arg[a]] for a in seq)
            token_letters.append(dec)
            letters.extend(dec)
        decoded_lines.append("".join(letters))
    m = s = ins = dele = tot = 0
    for dec, truth in zip(decoded_lines, truth_lines):
        a, b, c, d = levenshtein_counts(dec, truth)
        m += a; s += b; ins += c; dele += d; tot += len(truth)
    tok = sum(a == b for a, b in zip(token_letters, truth_tokens)) / len(truth_tokens)
    return {"char_accuracy": m / tot, "token_accuracy": tok}


def main():
    lm = CharLM(5)
    lm.train((DATA / "latin_lm.txt").read_text().splitlines())
    tokens_by_line = [l.split() for l in (DATA / "eval_cipher.txt").read_text().splitlines() if l.strip()]
    truth_lines = [l for l in (DATA / "eval_truth.txt").read_text().splitlines() if l.strip()]
    truth_tokens = [x for line in json.loads((DATA / "eval_truth_tokens.json").read_text()) for x in line]
    solver = Solver(tokens_by_line, lm, merges=300, seed=20261216)
    out = {}

    # 1. random mapping
    rng = random.Random(20261216)
    q_arg = {a: rng.randrange(26) for a in solver.vocab}
    out["random_mapping"] = eval_mapping(solver.seg_tokens, tokens_by_line, q_arg, truth_lines, truth_tokens)

    # 2. marginal-frequency mapping (no LM)
    q = solver.init_q_freq()
    q_arg = {a: int(np.argmax(p)) for a, p in q.items()}
    out["marginal_frequency"] = eval_mapping(solver.seg_tokens, tokens_by_line, q_arg, truth_lines, truth_tokens)

    # 3. segmentation diagnostic on dev against true glyph boundaries
    rows = list(csv.DictReader(open(WAVE1 / "data" / "naibbe_tables.csv", encoding="utf-8-sig")))
    by = defaultdict(lambda: defaultdict(set))
    for r in rows:
        state, table, letter = r["code"].split("_", 2)
        by[letter][state].add(r["glyphs"])

    def true_split(token, letters):
        if len(letters) == 1:
            return [token] if token in by[letters[0]]["unigram"] else None
        if len(letters) == 2:
            for i in range(1, len(token)):
                if token[:i] in by[letters[0]]["prefix"] and token[i:] in by[letters[1]]["suffix"]:
                    return [token[:i], token[i:]]
        return None

    dev_tokens = [l.split() for l in (DATA / "dev_cipher.txt").read_text().splitlines() if l.strip()]
    dev_truth_tokens = [x for line in json.loads((DATA / "dev_truth_tokens.json").read_text()) for x in line]
    dev_solver = Solver(dev_tokens, lm, merges=300, seed=20261216)
    tp = fp = fn = 0
    for tok, letters, seq in zip([t for line in dev_tokens for t in line], dev_truth_tokens, dev_solver.seg_tokens):
        ts = true_split(tok, letters)
        if ts is None:
            continue
        true_bounds = set()
        pos = 0
        for g in ts[:-1]:
            pos += len(g)
            true_bounds.add(pos)
        pred = set()
        pos = 0
        for a in seq[:-1]:
            pos += len(a)
            pred.add(pos)
        tp += len(true_bounds & pred)
        fp += len(pred - true_bounds)
        fn += len(true_bounds - pred)
    prec = tp / max(1, tp + fp)
    rec = tp / max(1, tp + fn)
    out["segmentation_dev"] = {"precision": prec, "recall": rec,
                               "f1": 2 * prec * rec / max(1e-9, prec + rec),
                               "true_boundaries": tp + fn, "pred_boundaries": tp + fp}
    print(json.dumps(out, indent=2))
    (DATA / "results_eval" / "controls.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
