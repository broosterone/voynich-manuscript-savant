"""Q39 exploratory control (post hoc, NOT pre-registered).

The pre-registered C2 shuffled signs *inside* each word. That is vacuous: the
Hauer-Kondrak profile is the sorted multiset of character multiplicities,
which a within-word permutation preserves exactly. This script instead
reallocates signs *across* word boundaries: the global character multiset and
every word length are preserved, the within-word repetition structure is
destroyed. It answers the question C2 was meant to ask."""
import json
import os
import random

import q39lib as L
from analyze import readings, D

SEED = 20261217
HEB = "udhr-heb.txt.tra"
N = 200


def cross_word_shuffle(toks, rng):
    pool = list("".join(toks))
    rng.shuffle(pool)
    out = []
    i = 0
    for w in toks:
        out.append("".join(pool[i:i + len(w)]))
        i += len(w)
    return out


def main():
    refs = L.load_references(os.path.join(D, "refs2021"), suffix=".txt.tra")
    q = L.profile_distribution(refs[HEB])
    cq = L.length_counts(refs[HEB])
    rng = random.Random(SEED)
    out = {}
    all_readings = dict(readings())
    for name in ["RK-raw", "ZL-char", "IT-char", "GC-v101"]:
        toks = all_readings[name]
        p = L.profile_distribution(toks)
        cp = L.length_counts(toks)
        obs = L.decompose(p, q)
        vals = []
        for _ in range(N):
            sh = cross_word_shuffle(toks, rng)
            ps = L.profile_distribution(sh)
            vals.append(L.decompose(ps, q)["within"])
        vals.sort()
        below = sum(1 for v in vals if v < obs["within"])
        out[name] = {"observed_within": obs["within"],
                     "shuffle_mean": sum(vals) / len(vals),
                     "shuffle_p05": vals[10], "shuffle_min": vals[0],
                     "fraction_below_observed": below / len(vals)}
        print(name, out[name])
    with open(os.path.join(D, "controls_exploratory.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
