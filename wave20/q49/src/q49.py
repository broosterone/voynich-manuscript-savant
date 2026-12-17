#!/usr/bin/env python3
"""Q49 - the reopening gate for stopped leads.

Runs the four pre-registered analyses:
  A1  coverage of R1/R2/R3 in the three policy documents (exact substrings)
  A2  independence witnesses (exact binomial computations)
  A3  junction-test power bounds (Clopper-Pearson)
  A4  gate verdicts on the coded ledger (data/cases.json)
  A5  exploratory keyword audit of PISTES decision paragraphs
Writes data/q49_out.json.
"""
import csv
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
DATA = os.path.join(ROOT, "data")


def binom_pmf(n, k, p):
    if p <= 0.0:
        return 1.0 if k == 0 else 0.0
    if p >= 1.0:
        return 1.0 if k == n else 0.0
    logp = (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
            + k * math.log(p) + (n - k) * math.log1p(-p))
    return math.exp(logp)


def binom_cdf(n, k, p):
    return sum(binom_pmf(n, i, p) for i in range(k + 1))


def binom_sf(n, k, p):
    return sum(binom_pmf(n, i, p) for i in range(k, n + 1))


def cp_bounds(k, n, alpha=0.05):
    """Exact Clopper-Pearson interval by bisection."""
    def bisect(f, target, increasing):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            v = f(mid)
            if (v < target) == increasing:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    lower = 0.0 if k == 0 else bisect(lambda p: binom_sf(n, k, p), alpha / 2, True)
    upper = 1.0 if k == n else bisect(lambda p: binom_cdf(n, k, p), alpha / 2, False)
    return lower, upper


def gate(case):
    statuses = {c: (case[c]["status"] if isinstance(case[c], dict) else case[c])
                for c in ("R1", "R2", "R3")}
    if any(s == "NOT_MET" for s in statuses.values()):
        verdict = "STAY_STOPPED"
    elif any(s == "UNDECIDABLE" for s in statuses.values()):
        verdict = "UNDECIDABLE"
    else:
        verdict = "REOPEN"
    return {"statuses": statuses, "verdict": verdict}


# ---------------------------------------------------------------- A1
def a1_coverage():
    checks = {
        "PISTES.md": [
            ("R1", "preuve nouvelle"),
            ("R2", "prédiction distincte"),
            ("R3", "contrôles positifs"),
        ],
        "BILAN_FINAL.md": [
            ("R1", "mêmes pages"),
            ("R1", "passage parallèle authentifié"),
            ("R2", "prédiction différente"),
            ("R2", "prédit un passage entier sans retouche"),
            ("R3", "contrôle positif"),
        ],
        "DECISIONS.md": [
            ("R1", "fait nouveau"),
            ("R1", "mêmes pages"),
            ("R1", "indépendance"),
            ("R2", "concurrentes"),
            ("R3", "contrôle positif"),
        ],
    }
    out = {}
    for doc, items in checks.items():
        with open(os.path.join(SRC, doc), encoding="utf-8") as fh:
            text = fh.read().replace("\u2019", "'")
        rows = []
        for cond, needle in items:
            rows.append({"condition": cond, "needle": needle,
                         "found": needle.replace("'", "'") in text})
        covered = sorted({r["condition"] for r in rows if r["found"]})
        out[doc] = {"rows": rows, "conditions_named": covered,
                    "all_three": covered == ["R1", "R2", "R3"]}
    return out


# ---------------------------------------------------------------- A2
def design(n, p0, p1, alpha=0.05):
    """One-sided binomial test of p0 vs p1: threshold, size, power."""
    k = min(k for k in range(n + 1) if binom_sf(n, k, p0) <= alpha)
    return k, binom_sf(n, k, p0), binom_sf(n, k, p1)


def a2_witnesses():
    # W1: correct design, buggy implementation (sign flip). R1 MET, R2 MET, R3 NOT MET.
    for n1 in range(5, 300):
        k1, alpha1, power1 = design(n1, 0.5, 0.8)
        if power1 >= 0.9:
            break
    c_bug = max(c for c in range(n1 + 1) if binom_cdf(n1, c, 0.5) <= 0.05)
    ctrl_w1 = binom_cdf(n1, c_bug, 0.8)
    w1 = {"n": n1, "design_threshold": k1, "design_alpha": alpha1,
          "design_power": power1, "buggy_threshold": c_bug,
          "control_power_implementation": ctrl_w1,
          "R1": "MET", "R2": "MET",
          "R3": "MET" if ctrl_w1 >= 0.8 else "NOT_MET"}

    # W2: calibrated instrument, empty contrast. R1 MET, R2 NOT MET, R3 MET.
    n2, k2, alpha2, power2 = 20, *design(20, 0.5, 0.8)
    sep_w2 = abs(binom_sf(n2, k2, 0.5) - binom_sf(n2, k2, 0.5))  # H = H' = 0.5
    w2 = {"n": n2, "threshold": k2, "alpha": alpha2, "control_power": power2,
          "separation": sep_w2, "R1": "MET",
          "R2": "MET" if sep_w2 >= 0.8 else "NOT_MET",
          "R3": "MET" if power2 >= 0.8 else "NOT_MET"}

    # W3: post-hoc event. R1 NOT MET, R2 MET, R3 MET.
    n3, x3 = 20, 17
    lr = binom_pmf(n3, x3, 0.8) / binom_pmf(n3, x3, 0.5)
    k3, alpha3, power3 = design(n3, 0.5, 0.8)
    w3 = {"n": n3, "observed": x3, "likelihood_ratio": lr,
          "detector_control_power": power3, "R1": "NOT_MET",
          "R2": "MET" if lr >= 3 else "NOT_MET",
          "R3": "MET" if power3 >= 0.8 else "NOT_MET"}

    for w in (w1, w2, w3):
        w["gate"] = gate(w)
    return {"W1": w1, "W2": w2, "W3": w3}


# ---------------------------------------------------------------- A3
def a3_power():
    points = {
        "injection_10pct": (16, 500),
        "injection_50pct": (441, 500),
        "macer_words": (2325, 3393),
        "ordinary_space_false_junctions": (3, 3606),
    }
    out = {}
    for name, (k, n) in points.items():
        lo, hi = cp_bounds(k, n)
        decision = "MET" if lo >= 0.8 else ("NOT_MET" if hi < 0.8 else "UNDECIDABLE")
        out[name] = {"k": k, "n": n, "rate": k / n, "cp95": [lo, hi],
                     "r3_decision": decision}
    # self-check of the CP implementation against a textbook case
    lo, hi = cp_bounds(8, 10)
    out["check_8_of_10"] = {"cp95": [lo, hi], "expected_approx": [0.4439, 0.9748],
                           "ok": abs(lo - 0.4439) < 0.001 and abs(hi - 0.9748) < 0.001}
    return out


# ---------------------------------------------------------------- A4
def a4_ledger():
    with open(os.path.join(DATA, "cases.json"), encoding="utf-8") as fh:
        cases = json.load(fh)["cases"]
    out = []
    for case in cases:
        g = gate(case)
        out.append({"id": case["id"], "title": case["title"], "role": case["role"],
                    "verdict": g["verdict"], "statuses": g["statuses"]})
    summary = {}
    for row in out:
        summary.setdefault(row["role"], []).append(row["verdict"])
    return {"rows": out, "summary": summary}


# ---------------------------------------------------------------- A5
def a5_audit():
    with open(os.path.join(SRC, "PISTES.md"), encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    paras = [(i + 1, ln) for i, ln in enumerate(lines) if ln.startswith("**")]
    pats = {
        "R1": r"témoins? historiques?|témoignage|preuves? (?:extérieures?|historiques?)|données extérieures|cliché|film|scans?|glose|passage parallèle|archives?|document",
        "R2": r"prédiction|prédire|prédit|départager|distinguer|concurrente",
        "R3": r"contrôle|sensibilité|puissance|aveugle|s'abstient|abstention",
    }
    kw_rows = []
    for lineno, ln in paras:
        hits = [c for c, p in pats.items() if re.search(p, ln, flags=re.IGNORECASE)]
        kw_rows.append({"line": lineno, "categories": hits})
    kw_counts = {c: sum(1 for r in kw_rows if c in r["categories"]) for c in pats}
    kw_counts["none"] = sum(1 for r in kw_rows if not r["categories"])

    manual = []
    with open(os.path.join(DATA, "manual_coding.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cats = [] if row["categories"] == "NONE" else row["categories"].split("+")
            manual.append({"line": int(row["line"]), "categories": cats,
                           "evidence": row["evidence"]})
    man_counts = {c: sum(1 for r in manual if c in r["categories"]) for c in ("R1", "R2", "R3")}
    man_counts["none"] = sum(1 for r in manual if not r["categories"])

    kw = {r["line"]: set(r["categories"]) for r in kw_rows}
    mn = {r["line"]: set(r["categories"]) for r in manual}
    agreement = {}
    for c in ("R1", "R2", "R3"):
        a = sum(1 for l in mn if (c in mn[l]) == (c in kw.get(l, set())))
        agreement[c] = a / len(mn)
    return {"n_paragraphs": len(manual), "keyword_counts": kw_counts,
            "manual_counts": man_counts, "agreement_keyword_vs_manual": agreement,
            "manual_rows": manual}


def main():
    out = {
        "A1_document_coverage": a1_coverage(),
        "A2_independence_witnesses": a2_witnesses(),
        "A3_junction_power": a3_power(),
        "A4_gate_ledger": a4_ledger(),
        "A5_keyword_audit_exploratory": a5_audit(),
    }
    with open(os.path.join(DATA, "q49_out.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)

    a1 = out["A1_document_coverage"]
    print("A1:", {d: v["all_three"] for d, v in a1.items()})
    print("A2:", {w: (v["R1"], v["R2"], v["R3"], v["gate"]["verdict"])
                  for w, v in out["A2_independence_witnesses"].items()})
    print("A3:", {k: (round(v["rate"], 4), [round(x, 4) for x in v["cp95"]], v["r3_decision"])
                  for k, v in out["A3_junction_power"].items() if k != "check_8_of_10"})
    print("A3 check:", out["A3_junction_power"]["check_8_of_10"])
    print("A4:", out["A4_gate_ledger"]["summary"])
    a5 = out["A5_keyword_audit_exploratory"]
    print("A5 keyword:", a5["keyword_counts"], "manual:", a5["manual_counts"],
          "agreement:", {k: round(v, 3) for k, v in a5["agreement_keyword_vs_manual"].items()})


if __name__ == "__main__":
    main()
