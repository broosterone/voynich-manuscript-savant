#!/usr/bin/env python3
"""Encode a fresh Latin plaintext with the wave-1 Naibbe encoder.

Uses naibbe.py from wave1/c1-naibbe/src (working encoder) with the
published glyph tables.  The optional ~3% space-deletion variant is not
used: the solver discards token boundaries anyway.

Outputs (data/):
  dev_cipher.txt / eval_cipher.txt     ciphertext lines (space-separated tokens)
  dev_truth.txt / eval_truth.txt       true plaintext letters per line (no spaces)
  dev_truth_tokens.json / eval_...     true letters for every ciphertext token
  calibration_meta.json               seed, split, counts
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
WAVE1 = Path("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave1/c1-naibbe")
sys.path.insert(0, str(WAVE1 / "src"))
import naibbe  # noqa: E402

SEED = 20261216
DEV_FRACTION = 0.6


def encode(lines, glyph_map, rng):
    cipher, truth, truth_tokens = [], [], []
    for line in lines:
        cleaned = naibbe.clean_line(line)
        if len(cleaned) < 20:
            continue
        tokens, _, ngrams = naibbe.encrypt_naibbe(
            cleaned, glyph_map, rng, use_78=True, unambiguous=True,
            respacing=naibbe.RESPACING)
        cipher.append(" ".join(tokens))
        truth.append("".join(ngrams))
        truth_tokens.append(ngrams)
    return cipher, truth, truth_tokens


def main():
    lines = [l for l in (DATA / "latin_plain.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    n_dev = int(len(lines) * DEV_FRACTION)
    splits = {"dev": lines[:n_dev], "eval": lines[n_dev:]}
    glyph_map = naibbe.load_glyph_table(str(WAVE1 / "data" / "naibbe_tables.csv"))
    meta = {"seed": SEED, "dev_fraction": DEV_FRACTION, "splits": {}, "source": "data/latin_plain.txt"}
    for name, subset in splits.items():
        rng = random.Random(SEED + (0 if name == "dev" else 1))
        cipher, truth, truth_tokens = encode(subset, glyph_map, rng)
        (DATA / f"{name}_cipher.txt").write_text("\n".join(cipher) + "\n", encoding="utf-8")
        (DATA / f"{name}_truth.txt").write_text("\n".join(truth) + "\n", encoding="utf-8")
        (DATA / f"{name}_truth_tokens.json").write_text(json.dumps(truth_tokens), encoding="utf-8")
        meta["splits"][name] = {
            "lines": len(cipher),
            "tokens": sum(len(t.split()) for t in cipher),
            "letters": sum(len(t) for t in truth),
            "cipher_chars": sum(len(t.replace(" ", "")) for t in cipher),
        }
    (DATA / "calibration_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
