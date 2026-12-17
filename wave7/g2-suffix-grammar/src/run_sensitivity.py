#!/usr/bin/env python3
"""G2 stage 3: pre-registered sensitivity analyses.

Configurations: k=2/K=8, k=2/K=16, k=3/K=12, and interior pairs (k=2/K=12).
Cheap measures + in-sample second-order gain at the matched sample size.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g2lib as g
from run_core import ORDER, corpus_seed

N_MATCH = 10000
N_NULL = 99


def interior_pairs(seqs):
    aa, bb = [], []
    for ln in seqs:
        if len(ln) < 3:
            continue
        arr = np.asarray(ln, dtype=np.int32)
        aa.append(arr[1:-2])
        bb.append(arr[2:-1])
    return np.concatenate(aa), np.concatenate(bb)


def interior_triples(seqs):
    aa, bb, cc = [], [], []
    for ln in seqs:
        if len(ln) < 4:
            continue
        arr = np.asarray(ln, dtype=np.int32)
        aa.append(arr[1:-3])
        bb.append(arr[2:-2])
        cc.append(arr[3:-1])
    return np.concatenate(aa), np.concatenate(bb), np.concatenate(cc)


CONFIGS = [("k2_K8", 2, 8, False), ("k2_K16", 2, 16, False),
           ("k3_K12", 3, 12, False), ("k2_K12_interior", 2, 12, True)]


def main():
    corpora = g.load_corpora()
    results = {}
    for name in ORDER:
        lines = corpora[name]
        results[name] = {}
        for cfg, k, kk, interior in CONFIGS:
            cls, classes, cnt = g.make_classes(lines, k=k, K=kk)
            seqs = g.class_sequences(lines, cls)
            Kc = kk + 1
            if interior:
                a, b = interior_pairs(seqs)
                tri = interior_triples(seqs)
            else:
                a, b = g.all_pairs(seqs)
                tri = g.all_triples(seqs)
            rng = np.random.default_rng(corpus_seed(name) + 100 + CONFIGS.index((cfg, k, kk, interior)))
            asub, bsub = g.subsample_pairs(a, b, N_MATCH, rng)
            tsub = g.subsample_triples(tri, N_MATCH, rng)
            M = g.count_matrix(asub, bsub, Kc)
            obs = {"S": g.sparsity(M), **g.forbidden(M), **g.symmetry(M),
                   **g.second_order_insample(*tsub, Kc)}
            null = {"S": [], "F_norm": [], "D_sym": [], "G2": []}
            rng2 = np.random.default_rng(corpus_seed(name) + 200 + CONFIGS.index((cfg, k, kk, interior)))
            for _ in range(N_NULL):
                sh = g.shuffle_within_lines(seqs, rng2)
                if interior:
                    aa, bb = interior_pairs(sh)
                    tt = interior_triples(sh)
                else:
                    aa, bb = g.all_pairs(sh)
                    tt = g.all_triples(sh)
                aa, bb = g.subsample_pairs(aa, bb, N_MATCH, rng2)
                tt = g.subsample_triples(tt, N_MATCH, rng2)
                MM = g.count_matrix(aa, bb, Kc)
                null["S"].append(g.sparsity(MM))
                null["F_norm"].append(g.forbidden(MM)["F_norm"])
                null["D_sym"].append(g.symmetry(MM)["D_sym"])
                null["G2"].append(g.second_order_insample(*tt, Kc)["G2"])
            results[name][cfg] = {
                "obs": {q: obs[q] for q in ("S", "F", "F_exp", "F_norm", "D_sym", "D_row", "G2")},
                "null": {q: float(np.mean(v)) for q, v in null.items()},
            }
        print(name, "sensitivity done", flush=True)
    (HERE.parent / "data" / "results_sensitivity.json").write_text(json.dumps(results, indent=1))
    print("wrote results_sensitivity.json")


if __name__ == "__main__":
    main()
