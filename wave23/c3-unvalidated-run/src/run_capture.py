#!/usr/bin/env python3
"""Run the C2 solver unchanged, but capture per-restart state for analysis.

The search loop below is copied verbatim from Solver.run() in solver.py
(same RNG calls, same order); the only additions are captures of each
restart's final q, score and decoded text. The best-restart output is
byte-identical to the CLI solver output.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from solver import ALPHABET, CharLM, Solver, load_tokens

def run_capture(solver, restarts=6, rounds=8, alpha=0.2, reseg_rounds=2):
    rng = __import__("random").Random(solver.seed)
    results = []
    captures = []
    for r in range(restarts):
        if r == 0:
            q = solver.init_q_freq()
        else:
            q = solver.init_q_random(rng, temperature=1.0)
        for phase in range(reseg_rounds + 1):
            for _ in range(rounds):
                q, decoded, token_letters = solver.em_round(q, alpha)
            if phase < reseg_rounds:
                solver.resegment(q, solver.build_atom_prior())
        text = "".join(ALPHABET[l] for line in decoded for l in line)
        score = solver.lm.score(text)
        results.append((score, r, q, decoded, token_letters))
        captures.append({
            "restart": r,
            "score": score,
            "q": {a: q[a].tolist() for a in solver.vocab},
            "decoded": ["".join(ALPHABET[l] for l in line) for line in decoded],
            "token_letters": token_letters,
        })
    results.sort(key=lambda x: -x[0])
    best = results[0]
    return {"score": best[0], "restart": best[1], "q": best[2],
            "decoded": best[3], "token_letters": best[4],
            "all_scores": [r[0] for r in results]}, captures

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cipher", required=True)
    ap.add_argument("--lm-text", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--merges", type=int, default=350)
    ap.add_argument("--restarts", type=int, default=6)
    ap.add_argument("--rounds", type=int, default=12)
    ap.add_argument("--reseg-rounds", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    lm = CharLM(order=5)
    lm.train(Path(args.lm_text).read_text(encoding="utf-8").splitlines())
    tokens_by_line = load_tokens(args.cipher)
    solver = Solver(tokens_by_line, lm, merges=args.merges, seed=args.seed)
    print(f"atoms: {len(solver.vocab)}", flush=True)
    result, captures = run_capture(solver, restarts=args.restarts,
                                   rounds=args.rounds, reseg_rounds=args.reseg_rounds)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "decoded.txt").write_text(
        "\n".join("".join(ALPHABET[l] for l in line) for line in result["decoded"]) + "\n",
        encoding="utf-8")
    metrics = {"lm_score": result["score"], "restart": result["restart"],
               "restart_scores": result["all_scores"], "atoms": len(solver.vocab)}
    (outdir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    inv = {i: a for a, i in solver.vocab.items()}
    restarts = []
    for c in captures:
        top = {inv[i]: int(np.argmax(c["q"][inv[i]])) for i in range(len(inv))}
        restarts.append({"restart": c["restart"], "score": c["score"],
                         "top_letter": {a: ALPHABET[l] for a, l in top.items()},
                         "top_prob": {a: float(max(c["q"][a])) for a in c["q"]}})
    (outdir / "restarts.json").write_text(json.dumps(restarts), encoding="utf-8")
    qstack = np.stack([np.array([captures[k]["q"][inv[i]] for i in range(len(inv))])
                       for k in range(len(captures))])  # (restart, atom, 26)
    np.savez(outdir / "q_restarts.npz", q=qstack,
             atoms=np.array([inv[i] for i in range(len(inv))]))
    (outdir / "token_letters.json").write_text(json.dumps(result["token_letters"]), encoding="utf-8")
    print(json.dumps(metrics, indent=2), flush=True)

if __name__ == "__main__":
    main()
