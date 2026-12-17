#!/usr/bin/env python3
"""C2b annealing solver: latent-class init + simulated annealing.

Usage (from the workstream root):
  python3 src/run.py solve --cipher data/dev_cipher.txt --lm data/latin_lm.txt \
      --truth data/dev_truth.txt --truth-tokens data/dev_truth_tokens.json \
      --outdir results/dev --restarts 5 --sweeps 100 --seed 20261217
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lm import CharLM, ALPHABET  # noqa: E402
from cipher import Corpus, load_tokens, load_truth, load_truth_tokens  # noqa: E402
from latent import latin_bigram_matrix, latent_init, latent_init_shared  # noqa: E402
from anneal import Annealer  # noqa: E402
from metrics import (evaluate, token_accuracy, token_letters_from_stream,  # noqa: E402
                     decoded_lines, oracle_key)


def sample_key(Q, rng):
    key = np.zeros(Q.shape[0], dtype=np.int8)
    for a in range(Q.shape[0]):
        key[a] = rng.choice(Q.shape[1], p=Q[a] / Q[a].sum())
    return key


def solve(corpus, lm, lm3, Q, restarts, sweeps, t0, t1, greedy, seed, block_moves=2.0,
          objective="lm"):
    T = lm3.trigram_tensor()   # proper order-3 LM (C2's order-5 tensor was unigram-only)
    counts = np.zeros(len(corpus.vocab))
    for seq in corpus.seg:
        for a in seq:
            counts[corpus.vocab[a]] += 1
    rng = np.random.default_rng(seed)
    results = []
    for r in range(restarts):
        if r == 0:
            key0 = Q.argmax(axis=1).astype(np.int8)
        else:
            key0 = sample_key(Q, rng)
        ann = Annealer(corpus, T, key0, seed=seed + r, counts=counts, mode=objective)
        t_start = time.time()
        ann.anneal(sweeps=sweeps, t0=t0, t1=t1, greedy_sweeps=greedy, block_moves=block_moves)
        text = "".join(ALPHABET[l] for l in ann.letters)
        score5 = lm.score(text)
        results.append({
            "restart": r,
            "score5": score5,
            "objective": ann.gen_score() if objective == "gen" else ann.full_score(),
            "letters": ann.letters.copy(),
            "key": ann.key.copy(),
            "seconds": time.time() - t_start,
        })
    results.sort(key=lambda x: -x["objective"])
    return results


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("solve")
    sp.add_argument("--cipher", required=True)
    sp.add_argument("--lm", required=True)
    sp.add_argument("--truth", default=None)
    sp.add_argument("--truth-tokens", default=None)
    sp.add_argument("--outdir", required=True)
    sp.add_argument("--merges", type=int, default=300)
    sp.add_argument("--inits", type=int, default=8)
    sp.add_argument("--restarts", type=int, default=5)
    sp.add_argument("--sweeps", type=int, default=100)
    sp.add_argument("--t0", type=float, default=2.0)
    sp.add_argument("--t1", type=float, default=0.02)
    sp.add_argument("--greedy", type=int, default=10)
    sp.add_argument("--block-moves", type=float, default=2.0)
    sp.add_argument("--seed", type=int, default=20261217)
    sp.add_argument("--control", choices=["none", "oracle", "random", "freq", "shuffled"],
                    default="none", help="known-answer / baseline controls")
    sp.add_argument("--init", choices=["ab", "shared"], default="shared",
                    help="latent init: separate A/B roles (ab) or shared K (shared)")
    sp.add_argument("--objective", choices=["lm", "gen"], default="gen",
                    help="lm = LM score only; gen = emission-normalised likelihood + LM")
    args = ap.parse_args()

    lm_lines = Path(args.lm).read_text(encoding="utf-8").splitlines()
    lm = CharLM(5)
    lm.train(lm_lines)
    lm3 = CharLM(3)
    lm3.train(lm_lines)
    tokens_by_line = load_tokens(args.cipher)
    corpus = Corpus(tokens_by_line, args.merges)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    truth = load_truth(args.truth) if args.truth else None
    truth_tokens = load_truth_tokens(args.truth_tokens) if args.truth_tokens else None

    t_start = time.time()
    metrics = {"control": args.control, "atoms": len(corpus.vocab),
               "tokens": corpus.n_tokens, "merges": args.merges}

    if args.control in ("oracle", "random", "freq"):
        if args.control == "oracle":
            key = oracle_key(corpus, truth_tokens)
        elif args.control == "random":
            rng = random.Random(args.seed)
            key = np.array([rng.randrange(26) for _ in range(len(corpus.vocab))], dtype=np.int8)
        else:
            from collections import Counter
            af = Counter(a for seq in corpus.seg for a in seq)
            order = sorted(af, key=lambda a: (-af[a], a))
            latin = [ord(c) - 97 for c in sorted(ALPHABET, key=lambda c: -lm.uni[c])]
            key = np.zeros(len(corpus.vocab), dtype=np.int8)
            for rank, a in enumerate(order):
                key[corpus.vocab[a]] = latin[min(25, rank * 26 // max(1, len(order)))]
        counts = np.zeros(len(corpus.vocab))
        for seq in corpus.seg:
            for a in seq:
                counts[corpus.vocab[a]] += 1
        ann = Annealer(corpus, lm3.trigram_tensor(), key, seed=args.seed,
                       counts=counts, mode=args.objective)
        letters = ann.letters
        results = [{"restart": 0, "score5": lm.score("".join(ALPHABET[l] for l in letters)),
                    "objective": ann.gen_score() if args.objective == "gen" else ann.full_score(),
                    "letters": letters, "key": key, "seconds": 0.0}]
    else:
        cipher_path = args.cipher
        if args.control == "shuffled":
            rng = random.Random(args.seed)
            shuf = []
            for line in tokens_by_line:
                out = []
                for tok in line:
                    chars = list(tok)
                    rng.shuffle(chars)
                    out.append("".join(chars))
                shuf.append(out)
            corpus = Corpus(shuf, args.merges)
        N = latin_bigram_matrix(lm_lines)
        if args.init == "shared":
            Q, info = latent_init_shared(corpus, N, inits=args.inits, seed=args.seed)
        else:
            Q, info = latent_init(corpus, N, inits=args.inits, seed=args.seed)
        metrics.update(info)
        results = solve(corpus, lm, lm3, Q, args.restarts, args.sweeps, args.t0, args.t1,
                        args.greedy, args.seed, args.block_moves, objective=args.objective)

    best = results[0]
    metrics["lm_score_5gram"] = best["score5"]
    metrics["objective_value"] = best["objective"]
    metrics["restart_scores"] = [r["score5"] for r in results]
    metrics["restart_objective"] = [r["objective"] for r in results]
    metrics["seconds"] = time.time() - t_start

    if truth is not None:
        dec_lines = decoded_lines(corpus, best["letters"])
        metrics["char_accuracy"] = evaluate(dec_lines, truth)
        if truth_tokens is not None:
            metrics["token_accuracy"] = token_accuracy(
                token_letters_from_stream(corpus, best["letters"]), truth_tokens)

    (outdir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (outdir / "decoded.txt").write_text(
        "\n".join(decoded_lines(corpus, best["letters"])) + "\n", encoding="utf-8")
    np.save(outdir / "best_key.npy", best["key"])
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
