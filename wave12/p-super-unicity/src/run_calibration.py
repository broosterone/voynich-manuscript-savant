#!/usr/bin/env python3
"""E1 calibration of the super-unicity check on codes with known answers.

The six cases C0-C5 were pre-registered in PRE-REGISTRATION.md together with
their expected outcomes.  During the first calibration run, C2
({a->0, b->01, c->011}) turned out to be uniquely decodable (the pre-registered
hand claim "L* = 3" was an arithmetic error; the product check and the
independent brute force both find no witness up to length 4).  The
pre-registered table is therefore reported unchanged, the deviation is
recorded, and one clearly labelled POST-HOC delayed-witness case C2b
(a->0, b->1, c->001; witness aab vs c at L* = 3) restores the intended
"sufficient length" control.
"""
from __future__ import annotations

import json
import os
import sys
from itertools import product as iproduct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from super_unicity import code_model, homophonic_model, min_witness_length

L_MAX = 6
BRUTE_MAX = 4

# Pre-registered exactly as in PRE-REGISTRATION.md.
CASES = {
    "C0_prefix_UD": (code_model({"a": [("0",)], "b": [("1", "0")], "c": [("1", "1")]}), None, "no witness <= 6"),
    "C1_nonUD_immediate": (code_model({"a": [("0",)], "b": [("0", "1")], "c": [("1", "0")]}), 2, "L* = 2"),
    "C2_nonUD_delayed": (code_model({"a": [("0",)], "b": [("0", "1")], "c": [("0", "1", "1")]}), 3, "no witness <= 2, L* = 3"),
    "C3_homophonic_overlap": (homophonic_model({"a": ["0", "1"], "b": ["1", "2"]}), 1, "L* = 1"),
    "C4_homophonic_disjoint": (homophonic_model({"a": ["0", "1"], "b": ["2", "3"]}), None, "no witness <= 6"),
    "C5_simple_substitution": (homophonic_model({"a": ["0"], "b": ["1"], "c": ["2"]}), None, "no witness <= 6"),
}

# Post-hoc, not pre-registered: a genuine delayed witness (found by exhaustive
# search over 3-codeword binary codes after the C2 deviation was discovered).
POST_HOC = {
    "C2b_nonUD_delayed_verified": (code_model({"a": [("0",)], "b": [("1",)], "c": [("0", "0", "1")]}), 3, "no witness <= 2, L* = 3 (aab vs c = 001)"),
}


def encode_all(T, plaintext):
    """All complete ciphertext strings for one plaintext."""
    edges = T.edges()
    start = (T.start, 0, ())
    seen = {start}
    stack = [start]
    outs = set()
    while stack:
        q, pos, buf = stack.pop()
        if pos == len(plaintext) and q in T.finals:
            outs.add(buf)
        for i in edges.get(q, []):
            _q, a, b, r = T.trans[i]
            if a is not None:
                if pos >= len(plaintext) or plaintext[pos] != a:
                    continue
                npos = pos + 1
            else:
                npos = pos
            nbuf = buf + b
            nxt = (r, npos, nbuf)
            if nxt not in seen and len(nbuf) <= 16:
                seen.add(nxt)
                stack.append(nxt)
    return outs


def brute_force_min_witness(T, L_max):
    alpha = T.input_alphabet()
    plains = []
    for n in range(1, L_max + 1):
        for tup in iproduct(alpha, repeat=n):
            plains.append("".join(tup))
    outs = {p: encode_all(T, p) for p in plains}
    best = None
    for i, p1 in enumerate(plains):
        for p2 in plains[i + 1:]:
            if outs[p1] & outs[p2]:
                m = max(len(p1), len(p2))
                if best is None or m < best:
                    best = m
    return best


def run_case(T, expected):
    prod = min_witness_length(T, L_MAX)
    if prod and prod.get("capped"):
        prod_L = "capped"
    elif prod:
        prod_L = prod["L_star"]
    else:
        prod_L = None
    brute_L = brute_force_min_witness(T, BRUTE_MAX)
    return {
        "expected_L_star": expected,
        "product_L_star": prod_L,
        "brute_force_L_star_capped4": brute_L,
        "product_match": prod_L == expected,
        "brute_match": (brute_L == expected) if expected is None or expected <= BRUTE_MAX else None,
        "witness": None if not prod or prod.get("capped") else prod["witness"],
    }


def main():
    results = {}
    for name, (T, expected, label) in CASES.items():
        r = run_case(T, expected)
        r["expected"] = label
        results[name] = r
        print(f"{name:30s} exp={str(expected):5s} product={str(r['product_L_star']):5s} "
              f"brute={str(r['brute_force_L_star_capped4']):5s} "
              f"{'OK' if r['product_match'] and r['brute_match'] is not False else 'MISMATCH'}")
    post = {}
    for name, (T, expected, label) in POST_HOC.items():
        r = run_case(T, expected)
        r["expected"] = label
        post[name] = r
        print(f"[post-hoc] {name:20s} exp={str(expected):5s} product={str(r['product_L_star']):5s} "
              f"brute={str(r['brute_force_L_star_capped4']):5s}")

    pre_all = all(r["product_match"] for r in results.values())
    agree = all(r["product_L_star"] == r["brute_force_L_star_capped4"]
                for r in results.values() if r["brute_force_L_star_capped4"] is not None or r["product_L_star"] is None)
    # exact agreement where both are within the brute-force bound
    agree = True
    for r in results.values():
        pl, bl = r["product_L_star"], r["brute_force_L_star_capped4"]
        if isinstance(pl, int) and pl > BRUTE_MAX:
            continue
        if pl != bl:
            agree = False
    out = {
        "L_max": L_MAX,
        "brute_max": BRUTE_MAX,
        "pre_registered_all_match": pre_all,
        "product_brute_agree": agree,
        "deviations": [
            "C2: pre-registered L* = 3 is wrong; {a->0,b->01,c->011} is uniquely decodable "
            "(product and brute force agree: no witness <= 4). Added post-hoc C2b with a verified "
            "delayed witness at L* = 3."
        ],
        "cases": results,
        "post_hoc": post,
    }
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "calibration.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"pre_registered_all_match={pre_all} product_brute_agree={agree}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
