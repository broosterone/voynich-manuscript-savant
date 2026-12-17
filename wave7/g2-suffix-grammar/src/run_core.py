#!/usr/bin/env python3
"""G2 stage 1: matrices, cheap measures, shuffle null, subsampling.

Writes data/results_core.json, data/matrices_<id>.csv, data/classes_<id>.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g2lib as g

N_MATCH = 10000
N_SUB = 200
N_NULL = 499
K = 12          # + OTHER
SUFFIX_K = 2


ORDER = ["ZL", "IT", "LATIN", "ITALIAN", "NAIBBE", "TIMM", "SHUF_V"]


def corpus_seed(name, base=g.SEED):
    return base + 1000 * ORDER.index(name)


def cheap_stats(a, b, Kc):
    M = g.count_matrix(a, b, Kc)
    out = {"S": g.sparsity(M)}
    out.update(g.forbidden(M))
    out.update(g.symmetry(M))
    return out, M


def main():
    corpora = g.load_corpora()
    order = ["ZL", "IT", "LATIN", "ITALIAN", "NAIBBE", "TIMM", "SHUF_V"]
    results = {}
    for ci, name in enumerate(order):
        lines = corpora[name]
        cls, classes, cnt = g.make_classes(lines, k=SUFFIX_K, K=K)
        seqs = g.class_sequences(lines, cls)
        Kc = K + 1
        a, b = g.all_pairs(seqs)
        tri = g.all_triples(seqs)
        rng = np.random.default_rng(corpus_seed(name))

        # full data
        M = g.count_matrix(a, b, Kc)
        full = {"tokens": int(sum(len(x) for x in lines)), "lines": len(seqs),
                "pairs": int(len(a)), "S": g.sparsity(M),
                **g.forbidden(M), **g.symmetry(M),
                **g.second_order_insample(*tri, Kc)}

        # fixed matched subsample
        asub, bsub = g.subsample_pairs(a, b, N_MATCH, rng)
        tsub = g.subsample_triples(tri, N_MATCH, rng)
        Msub = g.count_matrix(asub, bsub, Kc)
        match = {"S": g.sparsity(Msub), **g.forbidden(Msub),
                 **g.symmetry(Msub), **g.second_order_insample(*tsub, Kc)}

        # 200 resamples for intervals of the count-sensitive measures
        reps = {"S": [], "F": [], "F_norm": [], "D_sym": [], "D_row": []}
        rng2 = np.random.default_rng(corpus_seed(name) + 1)
        for _ in range(N_SUB):
            aa, bb = g.subsample_pairs(a, b, N_MATCH, rng2)
            MM = g.count_matrix(aa, bb, Kc)
            reps["S"].append(g.sparsity(MM))
            fo = g.forbidden(MM)
            reps["F"].append(fo["F"])
            reps["F_norm"].append(fo["F_norm"])
            sy = g.symmetry(MM)
            reps["D_sym"].append(sy["D_sym"])
            reps["D_row"].append(sy["D_row"])
        intervals = {k: [float(np.mean(v)), g.quantile(v, 0.025), g.quantile(v, 0.975)]
                     for k, v in reps.items()}

        # 499 within-line shuffles of the fixed subsample -> null
        # proper null for the matched sample: shuffle class ids within each
        # line of the full sequence, then draw N_MATCH pairs the same way
        rng3 = np.random.default_rng(corpus_seed(name) + 2)
        null = {"S": [], "F": [], "F_norm": [], "D_sym": [], "D_row": [], "G2": []}
        for _ in range(N_NULL):
            sh = g.shuffle_within_lines(seqs, rng3)
            aa, bb = g.all_pairs(sh)
            aa, bb = g.subsample_pairs(aa, bb, N_MATCH, rng3)
            MM = g.count_matrix(aa, bb, Kc)
            null["S"].append(g.sparsity(MM))
            fo = g.forbidden(MM)
            null["F"].append(fo["F"])
            null["F_norm"].append(fo["F_norm"])
            sy = g.symmetry(MM)
            null["D_sym"].append(sy["D_sym"])
            null["D_row"].append(sy["D_row"])
            tt = g.all_triples(sh)
            tt = g.subsample_triples(tt, N_MATCH, rng3)
            null["G2"].append(g.second_order_insample(*tt, Kc)["G2"])
        nullsum = {k: {"mean": float(np.mean(v)), "q95": g.quantile(v, 0.95),
                       "q025": g.quantile(v, 0.025), "q975": g.quantile(v, 0.975)}
                   for k, v in null.items()}

        def p_upper(obs, vals):
            vals = np.asarray(vals)
            return (1 + int((vals >= obs).sum())) / (1 + len(vals))

        def p_two(obs, vals):
            vals = np.asarray(vals)
            return (1 + int((np.abs(vals - np.mean(vals)) >= abs(obs - np.mean(vals))).sum())) / (1 + len(vals))

        pvals = {"S": p_upper(match["S"], null["S"]),
                 "F_norm": p_upper(match["F_norm"], null["F_norm"]),
                 "D_sym": p_two(match["D_sym"], null["D_sym"]),
                 "G2": p_upper(match["G2"], null["G2"])}

        results[name] = {"classes": classes,
                         "class_counts": {c: int(cnt.get(c, 0)) for c in classes[:-1]},
                         "full": full, "match": match,
                         "match_intervals": intervals,
                         "null": nullsum, "p": pvals}

        # save matrix
        with open(HERE.parent / "data" / f"matrices_{name}.csv", "w") as fh:
            fh.write("from\\to," + ",".join(classes) + "\\n")
            for i, row in enumerate(M):
                fh.write(classes[i] + "," + ",".join(str(int(x)) for x in row) + "\\n")
        with open(HERE.parent / "data" / f"classes_{name}.json", "w") as fh:
            json.dump({"classes": classes,
                       "counts": {c: int(v) for c, v in cnt.most_common(40)}},
                      fh, indent=1)
        print(name, "done", flush=True)

    (HERE.parent / "data" / "results_core.json").write_text(json.dumps(results, indent=1))
    print("wrote results_core.json")


if __name__ == "__main__":
    main()
