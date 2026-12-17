#!/usr/bin/env python3
"""EXPLORATORY robustness check for Experiment 3's CMI_2 surrogate null:
same test but with the *empirical* first-order chain (lambda = 1) instead of
the CV-smoothed one. The smoothed chain (lambda ~ 0.1) is almost unigram and
its plugin CMI_2 is not a fair 'first-order' reference (see Naibbe, where the
observed CMI_2 is below the smoothed surrogate). Writes data/exp3b_cmi_lambda1.json.
"""
import json
import sys

import numpy as np

from b8lib import load_corpus
from exp3 import encode, flatten, cmi2, make_sampler, CORPORA, SEED, NSURR

if __name__ == "__main__":
    names = sys.argv[1:] or CORPORA
    out = {}
    for name in names:
        enc, V = encode(load_corpus(name))
        flat, _ = flatten(enc)
        ta, tb, tc = [], [], []
        off = 0
        for line in enc:
            for i in range(len(line) - 2):
                ta.append(off + i)
                tb.append(off + i + 1)
                tc.append(off + i + 2)
            off += len(line)
        ta, tb, tc = np.array(ta), np.array(tb), np.array(tc)
        obs = cmi2(flat, ta, tb, tc, V)
        rng = np.random.RandomState(SEED + 11)
        surr = []
        for _ in range(NSURR):
            s = make_sampler(enc, V, 1.0, rng)
            sf, _ = flatten(s)
            surr.append(cmi2(sf, ta, tb, tc, V))
        surr = np.array(surr)
        out[name] = {
            "cmi_obs": obs,
            "surr_mean": float(surr.mean()),
            "surr_sd": float(surr.std()),
            "surr_p99": float(np.percentile(surr, 99)),
            "p": (1 + int(np.sum(surr >= obs))) / (1 + NSURR),
        }
        print(f"{name}: CMI2 obs={obs:.4f} surr(lambda=1)={surr.mean():.4f}+-{surr.std():.4f} "
              f"p={out[name]['p']:.3f}", flush=True)
        with open("data/exp3b_cmi_lambda1.json", "w") as fh:
            json.dump(out, fh, indent=1)
    print("done")
