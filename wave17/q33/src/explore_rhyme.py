"""E1 (exploratory): is an internal rhyme evidence beyond the lexicon?

Declared in Amendment 1 of PRE-REGISTRATION.md before this file was run.
"""
import json
import random
from pathlib import Path

import numpy as np

from analyze import CLASSES, load, suffix_class, is_clean

SEED = 20261217
NREP = 200


def rates(lines):
    r1 = r2 = n = 0
    for rec in lines:
        toks = [w for w in rec["tokens"] if is_clean(w)]
        if len(rec["tokens"]) < 5 or not toks:
            continue
        n += 1
        last = rec["tokens"][-1]
        if not is_clean(last):
            continue
        earlier = [w for w in rec["tokens"][:-1] if is_clean(w)]
        cls = suffix_class(last)
        r1 += int(any(suffix_class(w) == cls for w in earlier))
        tail = last[-2:]
        r2 += int(any(w.endswith(tail) for w in earlier))
    return r1 / n, r2 / n, n


def shuffle(lines, rng):
    words = [w for rec in lines for w in rec["tokens"]]
    perm = list(range(len(words)))
    rng.shuffle(perm)
    out, k = [], 0
    for rec in lines:
        n = len(rec["tokens"])
        out.append({"tokens": [words[j] for j in perm[k:k + n]]})
        k += n
    return out


def main():
    out = {}
    for name in ("ZL", "IT"):
        lines = load(name)
        o1, o2, n = rates(lines)
        rng = random.Random(SEED)
        n1, n2 = np.empty(NREP), np.empty(NREP)
        for r in range(NREP):
            sh = shuffle(lines, rng)
            n1[r], n2[r], _ = rates(sh)
        out[name] = {
            "n_lines": n, "rhyme1": o1, "rhyme2": o2,
            "null1_mean": float(n1.mean()), "null1_p95": float(np.quantile(n1, 0.95)),
            "null1_max": float(n1.max()),
            "null2_mean": float(n2.mean()), "null2_p95": float(np.quantile(n2, 0.95)),
            "null2_max": float(n2.max()),
        }
    with open(Path(__file__).resolve().parents[1] / "data" / "rhyme.json", "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
