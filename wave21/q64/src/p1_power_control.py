#!/usr/bin/env python3
"""P1 power control (pre-registered in PRE-REGISTRATION.md).

Question: can the evaluation pipeline reach the 0.60 token-accuracy bar at
all under the R1 BPE segmentation, given a near-perfect oracle mapping?

Method: each eval token is aligned to its true Naibbe glyph split (tables
from wave1/c1-naibbe, same logic as wave2/c2-solver/src/diagnose.py). Every
character inherits the letter of its true glyph. Each BPE atom votes with the
majority letter over its character span. Unvoted atoms fall back to the
frequency-rank mapping. This uses ground truth: it is a control, not a solver.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WAVE = Path("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16")
sys.path.insert(0, str(WAVE / "wave2" / "c2-solver" / "src"))
from solver import CharLM, Solver, ALPHABET, evaluate, token_accuracy  # noqa: E402

DATA = WAVE / "wave2" / "c2-solver" / "data"
WAVE1 = WAVE / "wave1" / "c1-naibbe"


def load_glyph_sets():
    rows = list(csv.DictReader(open(WAVE1 / "data" / "naibbe_tables.csv", encoding="utf-8-sig")))
    by = defaultdict(lambda: defaultdict(set))
    for r in rows:
        state, table, letter = r["code"].split("_", 2)
        by[letter][state].add(r["glyphs"])
    return by


def true_split(token, letters, by):
    if len(letters) == 1:
        return [token] if token in by[letters[0]]["unigram"] else None
    if len(letters) == 2:
        L1, L2 = letters
        for i in range(1, len(token)):
            if token[:i] in by[L1]["prefix"] and token[i:] in by[L2]["suffix"]:
                return [token[:i], token[i:]]
    return None


def main():
    tokens_by_line = [l.split() for l in (DATA / "eval_cipher.txt").read_text().splitlines() if l.strip()]
    truth_lines = [l for l in (DATA / "eval_truth.txt").read_text().splitlines() if l.strip()]
    truth_tokens = [x for line in json.loads((DATA / "eval_truth_tokens.json").read_text()) for x in line]
    by = load_glyph_sets()
    lm = CharLM(5)
    lm.train((DATA / "latin_lm.txt").read_text().splitlines())
    solver = Solver(tokens_by_line, lm, merges=300, seed=20261216)
    fallback = {a: int(max(p, key=p.get)) if isinstance(p, dict) else int(p.argmax())
                for a, p in solver.init_q_freq().items()}

    flat_tokens = [t for line in tokens_by_line for t in line]
    votes = defaultdict(Counter)
    unresolved = skipped_2letter = crossing = 0
    for tok, truth, seq in zip(flat_tokens, truth_tokens, solver.seg_tokens):
        sp = true_split(tok, truth, by)
        if sp is None:
            if len(truth) == 1:
                sp = [tok]
            else:
                unresolved += 1
                skipped_2letter += 1
                continue
        # character-level true letters
        labels = "".join(L * len(g) for g, L in zip(sp, truth))
        if len(labels) != len(tok):
            skipped_2letter += 1
            continue
        pos = 0
        for a in seq:
            if not tok.startswith(a, pos):
                break
            span = labels[pos:pos + len(a)]
            if len(set(span)) > 1:
                crossing += 1
            votes[a][Counter(span).most_common(1)[0][0]] += 1
            pos += len(a)

    mapping = {}
    n_fallback = 0
    for a in solver.vocab:
        if votes.get(a):
            mapping[a] = votes[a].most_common(1)[0][0]
        else:
            mapping[a] = fallback.get(a, "e")
            n_fallback += 1

    decoded_lines, token_letters = [], []
    idx = 0
    for line in tokens_by_line:
        letters = []
        for _tok in line:
            seq = solver.seg_tokens[idx]
            idx += 1
            dec = "".join(mapping[a] for a in seq)
            token_letters.append(dec)
            letters.extend(dec)
        decoded_lines.append([ALPHABET.index(c) for c in letters])
    ev = evaluate(decoded_lines, truth_lines)
    ev["token_accuracy"] = token_accuracy(token_letters, truth_tokens)
    ev.update({"atoms": len(solver.vocab), "fallback_atoms": n_fallback,
               "unresolved_2letter_tokens": unresolved, "crossing_atoms": crossing})
    print(json.dumps(ev, indent=2))
    out = ROOT / "data" / "P1_power_control.json"
    out.write_text(json.dumps(ev, indent=2))
    print("wrote", out)


if __name__ == "__main__":
    main()
