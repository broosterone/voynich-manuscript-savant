#!/usr/bin/env python3
"""G3 validation: does the POS generator reproduce the observed position grammar?

B6-style suffix class x position NMI, with three position classes
(first / middle / last). If POS carries the position structure of the text
(it must, in expectation), a failure of POS to explain within-line MI cannot
be dismissed as a straw-man null.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import corpora  # noqa: E402
import g3  # noqa: E402
import vstats  # noqa: E402

SUFFIXES = ("edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in")


def suffix_class(w):
    for s in SUFFIXES:
        if w.endswith(s):
            return s
    return "other"


def nmi_from_codes(s, p):
    mi = vstats.mi_pairs(s, p, max(s.max(), p.max()) + 1)
    return mi / vstats.entropy(np.bincount(s))


def analyse(cid, r_gen=20):
    lines = [ln for ln in corpora.load_corpus(cid) if len(ln) >= 2]
    c = g3.Corpus(cid, lines)
    sc = {}
    suffix_code = np.array([sc.setdefault(suffix_class(w), len(sc)) for w in c.vocab])
    obs = nmi_from_codes(suffix_code[c.flat], c.pos)
    probs = c.pos_probs()
    vals = []
    for r in range(r_gen):
        t = c.generate(probs, np.random.default_rng(g3.SEED + 1 + r))
        vals.append(nmi_from_codes(suffix_code[t], c.pos))
    vals = np.array(vals)
    return {"corpus": cid, "observed": float(obs), "pos_mean": float(vals.mean()),
            "pos_q025": float(np.percentile(vals, 2.5)), "pos_q975": float(np.percentile(vals, 97.5)),
            "n_reps": r_gen}


def main():
    out = {cid: analyse(cid) for cid in ("ZL", "IT", "LATIN")}
    path = HERE.parent / "data" / "position_nmi_check.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    for cid, r in out.items():
        print(f"{cid}: observed NMI {r['observed']:.4f}  POS {r['pos_mean']:.4f} "
              f"[{r['pos_q025']:.4f},{r['pos_q975']:.4f}]")


if __name__ == "__main__":
    main()
