#!/usr/bin/env python3
"""G2 stage 2: cross-validated second-order gain and its controls."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g2lib as g
from run_core import ORDER, corpus_seed, K, SUFFIX_K

N_MATCH = 10000
N_NULL = 100
N_SURR = 100


def take_lines(seqs, N, rng):
    order = rng.permutation(len(seqs))
    out, n = [], 0
    for i in order:
        out.append(seqs[i])
        n += max(0, len(seqs[i]) - 1)
        if n >= N:
            break
    return out


def main():
    corpora = g.load_corpora()
    results = {}
    for name in ORDER:
        lines = corpora[name]
        cls, classes, cnt = g.make_classes(lines, k=SUFFIX_K, K=K)
        seqs = g.class_sequences(lines, cls)
        Kc = K + 1
        rng = np.random.default_rng(corpus_seed(name) + 10)

        full = g.cv_gain(seqs, Kc, rng_seed=g.SEED)

        sub = take_lines(seqs, N_MATCH, rng)
        match = g.cv_gain(sub, Kc, rng_seed=g.SEED)

        rng_n = np.random.default_rng(corpus_seed(name) + 11)
        null = []
        for _ in range(N_NULL):
            sh = g.shuffle_within_lines(sub, rng_n)
            null.append(g.cv_gain(sh, Kc, rng_seed=g.SEED)["G2_cv"])

        rng_m = np.random.default_rng(corpus_seed(name) + 12)
        markov = []
        for _ in range(N_SURR):
            su = g.first_order_surrogate(sub, Kc, rng_m)
            markov.append(g.cv_gain(su, Kc, rng_seed=g.SEED)["G2_cv"])

        rng_c = np.random.default_rng(corpus_seed(name) + 13)
        copy = []
        for _ in range(N_SURR):
            su = g.second_order_copy_surrogate(sub, Kc, rng_c, p_copy=0.5)
            copy.append(g.cv_gain(su, Kc, rng_seed=g.SEED)["G2_cv"])

        def p_upper(obs, vals):
            vals = np.asarray(vals)
            return (1 + int((vals >= obs).sum())) / (1 + len(vals))

        results[name] = {
            "full": full,
            "match": match,
            "null": {"mean": float(np.mean(null)), "q95": g.quantile(null, .95),
                     "min": float(np.min(null)), "max": float(np.max(null))},
            "markov": {"mean": float(np.mean(markov)), "q95": g.quantile(markov, .95),
                       "q05": g.quantile(markov, .05), "min": float(np.min(markov)),
                       "max": float(np.max(markov))},
            "copy": {"mean": float(np.mean(copy)), "q05": g.quantile(copy, .05),
                     "q95": g.quantile(copy, .95), "min": float(np.min(copy)),
                     "max": float(np.max(copy))},
            "p_null": p_upper(match["G2_cv"], null),
            "n_null": N_NULL, "n_surr": N_SURR,
        }
        print(name, "gain done", flush=True)
    (HERE.parent / "data" / "results_gain.json").write_text(json.dumps(results, indent=1))
    print("wrote results_gain.json")


if __name__ == "__main__":
    main()
