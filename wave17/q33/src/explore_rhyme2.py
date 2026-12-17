"""E1 follow-up (exploratory): decomposition by class and penultimate control."""
import json
import random
from pathlib import Path

import numpy as np

from analyze import load, suffix_class, is_clean

SEED = 20261217
NREP = 200


def rates(lines, target_offset=1, split=False):
    """target_offset=1 -> last word, 2 -> penultimate word."""
    r1 = r2 = n = 0
    oth = spec = 0
    for rec in lines:
        toks = rec["tokens"]
        if len(toks) < 5 or target_offset >= len(toks):
            continue
        target = toks[-target_offset]
        if not is_clean(target):
            continue
        n += 1
        earlier = [w for w in toks[:-target_offset] if is_clean(w)]
        cls = suffix_class(target)
        hit = any(suffix_class(w) == cls for w in earlier)
        r1 += int(hit)
        r2 += int(any(w.endswith(target[-2:]) for w in earlier))
        if split:
            if cls == "other":
                oth += int(hit)
            else:
                spec += int(hit)
    return r1 / n, r2 / n, n, oth / n, spec / n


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
        rng = random.Random(SEED)
        sh = [shuffle(lines, rng) for _ in range(NREP)]
        res = {}
        for label, off in [("last", 1), ("penultimate", 2)]:
            o = rates(lines, off, split=True)
            nulls = np.array([rates(s, off, split=True) for s in sh])
            res[label] = {
                "n": o[2], "rhyme1": o[0], "rhyme2": o[1],
                "rhyme1_null_mean": float(nulls[:, 0].mean()),
                "rhyme1_null_p95": float(np.quantile(nulls[:, 0], 0.95)),
                "rhyme2_null_mean": float(nulls[:, 1].mean()),
                "rhyme2_null_p95": float(np.quantile(nulls[:, 1], 0.95)),
                "rhyme1_other": o[3], "rhyme1_other_null": float(nulls[:, 3].mean()),
                "rhyme1_specific": o[4], "rhyme1_specific_null": float(nulls[:, 4].mean()),
            }
        out[name] = res
    with open(Path(__file__).resolve().parents[1] / "data" / "rhyme_detail.json", "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
