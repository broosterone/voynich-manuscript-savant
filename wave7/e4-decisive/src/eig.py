#!/usr/bin/env python3
"""E4 expected-information-gain ranking of candidate decisive tests.

For each candidate test the outcome space and P(outcome | family) are stated
explicitly below. Those probabilities are subjective *planning* estimates, not
evidence: they encode how strongly each family predicts the possible results,
given the wave1-6 record. EIG is

    EIG(T) = H(prior) - E_o[ H(posterior | o) ]

in bits, computed for two priors (uniform; and a status prior reflecting the F0
matrix). The ranking is EIG per analyst-day of effort. A Dirichlet perturbation
of every likelihood row (200 draws) measures how stable the ranking is.

Outputs: ../data/eig.json
"""
import itertools
import json
import math
import os
import random

FAMILIES = ["NL", "CONLANG", "CIPHER", "HOAX", "SHORTHAND", "GLOSSOLALIA"]

PRIORS = {
    "uniform": {f: 1 / 6 for f in FAMILIES},
    # F0 statuses: conlang/shorthand "plausible", glossolalia "plausible (weak)",
    # NL/cipher/hoax "strained". Deliberately soft numbers, not evidence.
    "status": {"NL": 0.15, "CONLANG": 0.20, "CIPHER": 0.15, "HOAX": 0.15,
               "SHORTHAND": 0.20, "GLOSSOLALIA": 0.15},
}

# Each test: id, name, targeted families, effort in analyst-days, outcomes,
# and P(outcome | family) rows in FAMILIES order.
TESTS = [
    dict(
        id="T01", name="S_dep robustness across glyph inventories", target=["NL", "CIPHER"],
        effort=0.5, outcomes=["survives", "partial", "collapses"],
        rows={
            "NL": [0.35, 0.30, 0.35], "CONLANG": [0.55, 0.30, 0.15],
            "CIPHER": [0.35, 0.30, 0.35], "HOAX": [0.60, 0.30, 0.10],
            "SHORTHAND": [0.55, 0.30, 0.15], "GLOSSOLALIA": [0.55, 0.30, 0.15],
        }),
    dict(
        id="T02", name="Does S_dep survive conditioning on line position?", target=["HOAX", "CONLANG", "SHORTHAND"],
        effort=1.0, outcomes=["explained", "partial", "survives"],
        rows={
            "NL": [0.25, 0.35, 0.40], "CONLANG": [0.45, 0.30, 0.25],
            "CIPHER": [0.25, 0.35, 0.40], "HOAX": [0.50, 0.30, 0.20],
            "SHORTHAND": [0.45, 0.30, 0.25], "GLOSSOLALIA": [0.20, 0.35, 0.45],
        }),
    dict(
        id="T03", name="A/B and section decomposition of the anomaly triple", target=["HOAX", "CONLANG"],
        effort=1.0, outcomes=["uniform", "register-carried", "section-carried"],
        rows={
            "NL": [0.45, 0.35, 0.20], "CONLANG": [0.30, 0.45, 0.25],
            "CIPHER": [0.45, 0.35, 0.20], "HOAX": [0.25, 0.50, 0.25],
            "SHORTHAND": [0.30, 0.45, 0.25], "GLOSSOLALIA": [0.40, 0.35, 0.25],
        }),
    dict(
        id="T04", name="Resegmentation grid: cut Latin/cipher/generator streams into Voynich-like words", target=["CIPHER", "HOAX"],
        effort=2.0, outcomes=["reaches", "partial", "fails"],
        rows={
            "NL": [0.25, 0.35, 0.40], "CONLANG": [0.25, 0.35, 0.40],
            "CIPHER": [0.45, 0.30, 0.25], "HOAX": [0.40, 0.35, 0.25],
            "SHORTHAND": [0.30, 0.35, 0.35], "GLOSSOLALIA": [0.25, 0.35, 0.40],
        }),
    dict(
        id="T05", name="Position-conditioned homophone cipher calibrated to F7b", target=["CIPHER"],
        effort=2.0, outcomes=["matches", "partial", "fails"],
        rows={
            "NL": [0.10, 0.30, 0.60], "CONLANG": [0.10, 0.30, 0.60],
            "CIPHER": [0.40, 0.35, 0.25], "HOAX": [0.15, 0.30, 0.55],
            "SHORTHAND": [0.15, 0.30, 0.55], "GLOSSOLALIA": [0.05, 0.25, 0.70],
        }),
    dict(
        id="T06", name="Chaining generator sweep calibrated to F4 = 0.18", target=["HOAX", "CONLANG"],
        effort=2.0, outcomes=["reaches", "partial", "fails"],
        rows={
            "NL": [0.10, 0.30, 0.60], "CONLANG": [0.35, 0.35, 0.30],
            "CIPHER": [0.25, 0.35, 0.40], "HOAX": [0.45, 0.35, 0.20],
            "SHORTHAND": [0.25, 0.35, 0.40], "GLOSSOLALIA": [0.25, 0.35, 0.40],
        }),
    dict(
        id="T07", name="Natural-language register/language band (12+ matched corpora)", target=["NL"],
        effort=6.0, outcomes=["inside", "near", "outside"],
        rows={
            "NL": [0.55, 0.30, 0.15], "CONLANG": [0.10, 0.25, 0.65],
            "CIPHER": [0.10, 0.25, 0.65], "HOAX": [0.10, 0.25, 0.65],
            "SHORTHAND": [0.10, 0.25, 0.65], "GLOSSOLALIA": [0.10, 0.25, 0.65],
        }),
    dict(
        id="T08", name="Conlang battery incl. paradigm-regularity statistic", target=["CONLANG"],
        effort=6.0, outcomes=["inside", "near", "outside"],
        rows={
            "NL": [0.15, 0.25, 0.60], "CONLANG": [0.45, 0.30, 0.25],
            "CIPHER": [0.10, 0.25, 0.65], "HOAX": [0.20, 0.30, 0.50],
            "SHORTHAND": [0.20, 0.30, 0.50], "GLOSSOLALIA": [0.15, 0.25, 0.60],
        }),
    dict(
        id="T09", name="Shorthand/abbreviature battery (5+ corpora)", target=["SHORTHAND"],
        effort=10.0, outcomes=["inside", "near", "outside"],
        rows={
            "NL": [0.15, 0.25, 0.60], "CONLANG": [0.15, 0.25, 0.60],
            "CIPHER": [0.10, 0.25, 0.65], "HOAX": [0.10, 0.25, 0.65],
            "SHORTHAND": [0.40, 0.30, 0.30], "GLOSSOLALIA": [0.10, 0.20, 0.70],
        }),
    dict(
        id="T10", name="Glossolalia corpus battery (10+ speakers)", target=["GLOSSOLALIA"],
        effort=4.0, outcomes=["inside", "near", "outside"],
        rows={
            "NL": [0.05, 0.15, 0.80], "CONLANG": [0.10, 0.20, 0.70],
            "CIPHER": [0.05, 0.15, 0.80], "HOAX": [0.10, 0.20, 0.70],
            "SHORTHAND": [0.05, 0.15, 0.80], "GLOSSOLALIA": [0.40, 0.25, 0.35],
        }),
    dict(
        id="T11", name="MDL model comparison: language vs cipher+plaintext vs generator", target=["NL", "CIPHER", "HOAX"],
        effort=8.0, outcomes=["language wins", "cipher wins", "generator wins", "inconclusive"],
        rows={
            "NL": [0.50, 0.15, 0.10, 0.25], "CONLANG": [0.35, 0.15, 0.15, 0.35],
            "CIPHER": [0.10, 0.45, 0.15, 0.30], "HOAX": [0.10, 0.15, 0.40, 0.35],
            "SHORTHAND": [0.30, 0.15, 0.10, 0.45], "GLOSSOLALIA": [0.15, 0.10, 0.25, 0.50],
        }),
    dict(
        id="T12", name="Strongest meaningless generator with a parameter budget", target=["HOAX"],
        effort=5.0, outcomes=["reaches_few_params", "reaches_many_params", "fails"],
        rows={
            "NL": [0.05, 0.10, 0.85], "CONLANG": [0.10, 0.15, 0.75],
            "CIPHER": [0.10, 0.10, 0.80], "HOAX": [0.35, 0.35, 0.30],
            "SHORTHAND": [0.10, 0.15, 0.75], "GLOSSOLALIA": [0.10, 0.15, 0.75],
        }),
    dict(
        id="T13", name="Class-level paragraph chaining (B9 next test, power-boosted)", target=["NL"],
        effort=2.0, outcomes=["detected", "not_detected"],
        rows={
            "NL": [0.45, 0.55], "CONLANG": [0.30, 0.70], "CIPHER": [0.20, 0.80],
            "HOAX": [0.15, 0.85], "SHORTHAND": [0.30, 0.70], "GLOSSOLALIA": [0.10, 0.90],
        }),
    dict(
        id="T15", name="Anomaly concentration on ZL/IT disagreement lines", target=["NL", "CIPHER"],
        effort=1.0, outcomes=["concentrated", "uniform", "absent_on_agree"],
        rows={
            "NL": [0.35, 0.45, 0.20], "CONLANG": [0.15, 0.50, 0.35],
            "CIPHER": [0.35, 0.45, 0.20], "HOAX": [0.15, 0.50, 0.35],
            "SHORTHAND": [0.15, 0.50, 0.35], "GLOSSOLALIA": [0.20, 0.50, 0.30],
        }),
    dict(
        id="T14", name="Second homophonic control + more cipher families", target=["CIPHER"],
        effort=3.0, outcomes=["new_family_matches", "no_change", "worse"],
        rows={
            "NL": [0.10, 0.75, 0.15], "CONLANG": [0.10, 0.75, 0.15],
            "CIPHER": [0.30, 0.60, 0.10], "HOAX": [0.15, 0.70, 0.15],
            "SHORTHAND": [0.10, 0.75, 0.15], "GLOSSOLALIA": [0.10, 0.75, 0.15],
        }),
]


def entropy(probs):
    return -sum(p * math.log2(p) for p in probs if p > 0)


def eig(test, prior):
    rows = test["rows"]
    # validate
    for f, row in rows.items():
        assert len(row) == len(test["outcomes"]), (test["id"], f)
        assert abs(sum(row) - 1) < 1e-9, (test["id"], f, sum(row))
    prior_vec = [prior[f] for f in FAMILIES]
    h_prior = entropy(prior_vec)
    n_out = len(test["outcomes"])
    p_out = [sum(prior_vec[i] * rows[FAMILIES[i]][o] for i in range(len(FAMILIES))) for o in range(n_out)]
    expected_post = 0.0
    for o in range(n_out):
        if p_out[o] <= 0:
            continue
        post = [(prior_vec[i] * rows[FAMILIES[i]][o]) / p_out[o] for i in range(len(FAMILIES))]
        expected_post += p_out[o] * entropy(post)
    return h_prior - expected_post


def target_shift(test, prior):
    """Expected mean absolute posterior shift of the targeted families (L1)."""
    rows = test["rows"]
    prior_vec = [prior[f] for f in FAMILIES]
    n_out = len(test["outcomes"])
    p_out = [sum(prior_vec[i] * rows[FAMILIES[i]][o] for i in range(len(FAMILIES))) for o in range(n_out)]
    shift = 0.0
    for o in range(n_out):
        if p_out[o] <= 0:
            continue
        post = [(prior_vec[i] * rows[FAMILIES[i]][o]) / p_out[o] for i in range(len(FAMILIES))]
        idx = [FAMILIES.index(f) for f in test["target"]]
        shift += p_out[o] * sum(abs(post[i] - prior_vec[i]) for i in idx) / len(idx)
    return shift


def perturb_and_rank(seed=20261216, draws=200):
    rng = random.Random(seed)
    base = {t["id"]: eig(t, PRIORS["status"]) for t in TESTS}
    top5 = {t["id"]: 0 for t in TESTS}
    ranks = {t["id"]: [] for t in TESTS}
    for _ in range(draws):
        vals = {}
        for t in TESTS:
            rows = {}
            for f in FAMILIES:
                row = t["rows"][f]
                noisy = [max(1e-6, p + rng.uniform(-0.10, 0.10)) for p in row]
                s = sum(noisy)
                rows[f] = [p / s for p in noisy]
            vals[t["id"]] = eig(dict(t, rows=rows), PRIORS["status"])
        order = sorted(vals, key=vals.get, reverse=True)
        for rank, tid in enumerate(order):
            ranks[tid].append(rank + 1)
            if rank < 5:
                top5[tid] += 1
    return base, {k: v / draws for k, v in top5.items()}, {k: sorted(v)[len(v) // 2] for k, v in ranks.items()}


def main():
    out = {"priors": PRIORS, "tests": []}
    for t in TESTS:
        out["tests"].append(dict(
            id=t["id"], name=t["name"], target=t["target"], effort_days=t["effort"],
            outcomes=t["outcomes"],
            eig_uniform=round(eig(t, PRIORS["uniform"]), 4),
            eig_status=round(eig(t, PRIORS["status"]), 4),
            eig_per_day_uniform=round(eig(t, PRIORS["uniform"]) / t["effort"], 4),
            eig_per_day_status=round(eig(t, PRIORS["status"]) / t["effort"], 4),
            target_shift_status=round(target_shift(t, PRIORS["status"]), 4),
        ))
    base, top5, median_rank = perturb_and_rank()
    for rec in out["tests"]:
        rec["top5_frequency_perturbed"] = round(top5[rec["id"]], 3)
        rec["median_rank_perturbed"] = median_rank[rec["id"]]
    out["h_prior_uniform"] = round(entropy([1 / 6] * 6), 4)
    out["h_prior_status"] = round(entropy([PRIORS["status"][f] for f in FAMILIES]), 4)
    out["tests"].sort(key=lambda r: r["eig_per_day_status"], reverse=True)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "eig.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    for r in out["tests"]:
        print(f"{r['id']}  EIG_status={r['eig_status']:.3f}  EIG/day={r['eig_per_day_status']:.3f}  "
              f"top5={r['top5_frequency_perturbed']:.2f}  {r['name'][:60]}")


if __name__ == "__main__":
    main()
