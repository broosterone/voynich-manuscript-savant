"""Descriptive junction profile: which suffixes drive the Suf2 junction excess,
and is there a dy -> dy junction affinity? (Exploratory, no gate.)"""
import json
import os

import numpy as np
from scipy.stats import fisher_exact

from parse import parse, p0_records

DATA = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
SEED = 20261216


def junctions(path):
    corpus = parse(path)
    pairs = []
    for page in corpus["order"]:
        plines = []
        for lineno, meta, toks, ps, pe in p0_records(corpus["pages"][page]):
            plines.append((lineno, toks))
        for k in range(len(plines) - 1):
            l1, t1 = plines[k]
            l2, t2 = plines[k + 1]
            if l2 == l1 + 1 and t1 and t2:
                pairs.append((t1[-1], t2[0], page))
    return pairs


def main():
    rng = np.random.default_rng(SEED)
    out = {}
    for name, fn in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        pairs = junctions(os.path.join(DATA, fn))
        n = len(pairs)
        fin_dy = np.array([a.endswith("dy") for a, b, p in pairs])
        ini_dy = np.array([b.endswith("dy") for a, b, p in pairs])
        a = int((fin_dy & ini_dy).sum()); b = int((fin_dy & ~ini_dy).sum())
        c = int((~fin_dy & ini_dy).sum()); d = int((~fin_dy & ~ini_dy).sum())
        orv, p = fisher_exact([[a, b], [c, d]])
        exp = (a + b) * (a + c) / n
        # which suffixes account for suffix-2 matches
        from collections import Counter
        match_suf = Counter()
        for x, y, _ in pairs:
            if len(x) >= 3 and len(y) >= 3 and x[-2:] == y[-2:]:
                match_suf[x[-2:]] += 1
        out[name] = {"junctions": n, "dy_2x2": {"final_dy_initial_dy": a, "final_dy_initial_not": b,
                                               "final_not_initial_dy": c, "final_not_initial_not": d,
                                               "or": orv, "fisher_p": float(p), "expected_dd": exp},
                     "top_matching_suffixes": match_suf.most_common(10)}
        print(name, json.dumps(out[name], indent=1))
    with open(os.path.join(OUT, "junction_profile.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
