#!/usr/bin/env python3
"""Regenerate the 13x13 count matrices as proper CSV (fixes escaped newlines)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g2lib as g
from run_core import ORDER, K, SUFFIX_K

DATA = HERE.parent / "data"
corpora = g.load_corpora()
for name in ORDER:
    lines = corpora[name]
    cls, classes, cnt = g.make_classes(lines, k=SUFFIX_K, K=K)
    seqs = g.class_sequences(lines, cls)
    a, b = g.all_pairs(seqs)
    M = g.count_matrix(a, b, K + 1)
    with open(DATA / f"matrices_{name}.csv", "w") as fh:
        fh.write("from_to," + ",".join(classes) + "\n")
        for i, row in enumerate(M):
            fh.write(classes[i] + "," + ",".join(str(int(x)) for x in row) + "\n")
    print(name, "matrix rewritten", M.sum())
