#!/usr/bin/env python3
"""G2: structural summaries of the saved 13x13 matrices."""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
ORDER = ["ZL", "IT", "LATIN", "ITALIAN", "NAIBBE", "TIMM", "SHUF_V"]


def load(name):
    with open(DATA / f"matrices_{name}.csv") as fh:
        rows = list(csv.reader(fh))
    classes = rows[0][1:]
    M = np.array([[int(x) for x in r[1:]] for r in rows[1:]], dtype=float)
    return classes, M


def entropy(p):
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def main():
    out = {}
    for name in ORDER:
        classes, M = load(name)
        N = M.sum()
        rows = M.sum(axis=1)
        cols = M.sum(axis=0)
        P = M / N
        diag = float(np.trace(P))
        diag_ind = float((rows / N * cols / N).sum())
        rowp = np.divide(M, rows[:, None], out=np.zeros_like(M), where=rows[:, None] > 0)
        row_ent = np.array([entropy(r) for r in rowp])
        w = rows / N
        Hj = entropy(P.flatten())
        eff = 2 ** Hj
        # top transitions by lift, count >= 20
        lifts = []
        for i in range(len(classes)):
            for j in range(len(classes)):
                E = rows[i] * cols[j] / N
                if M[i, j] >= 20 and E > 0:
                    lifts.append((float(M[i, j] / E), classes[i], classes[j], int(M[i, j]), float(E)))
        lifts.sort(reverse=True)
        # diagonal detail
        diags = sorted([(float(P[i, i]), classes[i], int(M[i, i]),
                         float(rows[i] * cols[i] / N)) for i in range(len(classes))], reverse=True)
        out[name] = {
            "N_pairs": int(N),
            "diag_share": diag,
            "diag_expected": diag_ind,
            "diag_ratio": diag / diag_ind if diag_ind else float("nan"),
            "effective_transitions": eff,
            "effective_fraction": eff / len(classes),
            "mean_row_entropy_norm": float((w * row_ent / math.log2(len(classes))).sum()),
            "top_lift": [{"lift": l, "from": a, "to": b, "n": n, "expected": e}
                         for l, a, b, n, e in lifts[:8]],
            "top_diagonal": [{"p": p, "class": c, "n": n, "expected": e} for p, c, n, e in diags[:6]],
        }
    (DATA / "results_summary.json").write_text(json.dumps(out, indent=1))
    for name in ORDER:
        o = out[name]
        print(f"{name:8s} N={o['N_pairs']:6d} diag={o['diag_share']:.3f} "
              f"(ind {o['diag_expected']:.3f}, x{o['diag_ratio']:.2f}) "
              f"eff={o['effective_transitions']:.1f}/{13} rowH={o['mean_row_entropy_norm']:.2f}")
    print("wrote results_summary.json")


if __name__ == "__main__":
    main()
