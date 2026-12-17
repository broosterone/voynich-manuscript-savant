"""Q39 pre-registered controls C1-C3 (see PRE-REGISTRATION.md)."""
import json
import os
import random

import q39lib as L
from analyze import readings, D

SEED = 20261217
HEB = "udhr-heb.txt.tra"


def prof(toks):
    return L.profile_distribution(toks), L.length_counts(toks)


def dist_to_heb(p, cp, q, cq):
    dec = L.decompose(p, q)
    eq = L.equal_length_distance(p, q, cp, cq)
    return {"total": dec["total"], "length": dec["length"],
            "within": dec["within"], "equal": eq}


def shuffle_word_signs(toks, rng):
    out = []
    for w in toks:
        chars = list(w)
        rng.shuffle(chars)
        out.append("".join(chars))
    return out


def main():
    refs = L.load_references(os.path.join(D, "refs2021"), suffix=".txt.tra")
    heb = refs[HEB]
    q = L.profile_distribution(heb)
    cq = L.length_counts(heb)
    out = {}
    rng = random.Random(SEED)

    # C1: random sign bijection on ZL-char leaves every distance unchanged.
    toks = dict(readings())["ZL-char"]
    alphabet = sorted(set("".join(toks)))
    perm = alphabet[:]
    rng.shuffle(perm)
    mapping = dict(zip(alphabet, perm))
    sub = ["".join(mapping[c] for c in w) for w in toks]
    p0, c0 = prof(toks)
    p1, c1 = prof(sub)
    d0 = dist_to_heb(p0, c0, q, cq)
    d1 = dist_to_heb(p1, c1, q, cq)
    out["C1"] = {"original": d0, "substituted": d1,
                 "max_abs_diff": max(abs(d0[k] - d1[k]) for k in d0),
                 "pass": all(abs(d0[k] - d1[k]) <= 1e-12 for k in d0)}

    # C2: 200 within-word shuffles vs Hebrew, for RK-raw and ZL-char.
    out["C2"] = {}
    for name in ["RK-raw", "ZL-char"]:
        toks = dict(readings())[name]
        p, cp = prof(toks)
        obs = dist_to_heb(p, cp, q, cq)
        vals = []
        for _ in range(200):
            sh = shuffle_word_signs(toks, rng)
            ps, cs = prof(sh)
            vals.append(dist_to_heb(ps, cs, q, cq)["within"])
        vals.sort()
        below = sum(1 for v in vals if v < obs["within"])
        out["C2"][name] = {"observed_within": obs["within"],
                           "shuffle_mean": sum(vals) / len(vals),
                           "shuffle_p05": vals[10],
                           "shuffle_min": vals[0],
                           "fraction_below_observed": below / len(vals),
                           "pass": obs["within"] <= vals[10]}

    # C3: known-answer attribution.
    # (a) Hebrew with signs shuffled inside words: d_length = 0, d_within > 0.
    heb_shuf = shuffle_word_signs(heb, rng)
    pa, ca = prof(heb_shuf)
    da = dist_to_heb(pa, ca, q, cq)
    # (b) Hebrew with one fresh novel sign appended to every word.
    heb_long = [w + "Z" for w in heb]
    pb, cb = prof(heb_long)
    db = dist_to_heb(pb, cb, q, cq)
    out["C3"] = {"a_shuffled_hebrew": da, "b_hebrew_plus_novel_sign": db,
                 "a_length_is_zero": abs(da["length"]) <= 1e-12,
                 "a_within_positive": da["within"] > 0,
                 "b_length_positive": db["length"] > 0,
                 "b_within_smaller_than_a": db["within"] < da["within"],
                 "pass": (abs(da["length"]) <= 1e-12 and da["within"] > 0
                          and db["length"] > 0 and db["within"] < da["within"])}

    with open(os.path.join(D, "controls.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
