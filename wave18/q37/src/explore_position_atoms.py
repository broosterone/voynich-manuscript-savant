#!/usr/bin/env python3
"""EXPLORATORY (not pre-registered): position-aware atom identity.

A prefix glyph and a suffix glyph with the same string are different atoms.
Added after the confirmatory results; it cannot change any pre-registered
verdict. Runs the staircase at k = 17 and k = 23 only.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_experiments import (load_glyph_sets, true_split, load_tokens, load_truth,
                             CorpusSolver, em_run, extend_q, metrics, glyph_letters)
from solver import CharLM

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "results"


def build(name, by, vocab=None):
    tokens = load_tokens(DATA / f"{name}_cipher.txt")
    truth = load_truth(DATA / f"{name}_truth.txt")
    truth_tokens = [x for line in json.loads((DATA / f"{name}_truth_tokens.json").read_text())
                    for x in line]
    flat = [t for line in tokens for t in line]
    seg, pairs = [], []
    for tok, letters in zip(flat, truth_tokens):
        sp = true_split(tok, letters, by)
        if sp is None:
            sp = [tok]
        else:
            pairs.extend((a + "#" + str(i), L) for i, (a, L) in enumerate(zip(sp, letters)))
        seg.append([a + "#" + str(i) for i, a in enumerate(sp)])
    if vocab is None:
        vocab = {}
    for seq in seg:
        for a in seq:
            if a not in vocab:
                vocab[a] = len(vocab)
    return dict(tokens=tokens, truth=truth, truth_tokens=truth_tokens, seg=seg,
                pairs=pairs, vocab=vocab)


def main():
    by = load_glyph_sets()
    lm = CharLM(order=5)
    lm.train((DATA / "latin_lm.txt").read_text(encoding="utf-8").splitlines())
    dev = build("dev", by)
    ev = build("eval", by, vocab=dev["vocab"])
    sdev = CorpusSolver(dev["tokens"], lm, dev["seg"])
    sev = CorpusSolver(ev["tokens"], lm, ev["seg"], vocab=dev["vocab"])
    gl = glyph_letters(dev["pairs"])
    effective = sorted({L for L in "".join(ev["truth_tokens"])})
    known_order = sorted(effective, key=lambda c: (-lm.uni.get(c, 0), c))
    out = {}
    for k in (12, 17, 23):
        known = set(known_order[:k])
        clamp = {a: next(iter(ls)) for a, ls in gl.items()
                 if len(ls) == 1 and next(iter(ls)) in known}
        q = sdev.init_q_freq()
        q, _, _ = em_run(sdev, q, 8, clamp=clamp)
        q, _ = extend_q(sev, q)
        m = metrics(sev, q, ev)
        out[str(k)] = {"clamped_atoms": len(clamp), "atoms": len(dev["vocab"]),
                       "char_accuracy": m["char_accuracy"],
                       "token_accuracy": m["token_accuracy"]}
        print(k, out[str(k)])
    (OUT / "exploratory_position_atoms.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
