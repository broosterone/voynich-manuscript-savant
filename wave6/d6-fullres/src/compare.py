#!/usr/bin/env python3
"""D6: compare full-resolution metrics and calls with the wave5/d2-ink results at 1600 px.
Implements R1 (metric drift in units of the D2 cross-page MAD) and R2 (call-set comparison).
Writes data/comparison_metrics.csv and data/comparison_calls.json."""
import csv, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
D2 = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave5/d2-ink/data"

SAMPLE = ["3r", "40v", "67r", "68r", "71r", "73v", "75v", "82v", "93v", "95v", "104r", "116r"]
METRICS1 = ["ink_L5", "contrast", "stroke_radius", "coverage", "ink_b"]
METRICS2 = ["wash_b", "deep_frac", "stroke_radius25", "cov25", "bg_tile_sd"]


def mad(x):
    return float(np.median(np.abs(np.array(x) - np.median(x))))


def main():
    full1 = {r["label"]: r for r in json.load(open(os.path.join(DATA, "metrics_full.json"))) if r["section"] != "control"}
    d21 = {r["label"]: r for r in json.load(open(os.path.join(D2, "metrics.json"))) if r["section"] != "control"}
    full2 = {r["label"]: r for r in json.load(open(os.path.join(DATA, "metrics_full.json"))) if r["section"] != "control"}
    d22 = {r["label"]: r for r in json.load(open(os.path.join(D2, "metrics2.json"))) if r["section"] != "control"}

    rows = []
    for stage, full, d2, metrics in (("stage1", full1, d21, METRICS1), ("stage2", full2, d22, METRICS2)):
        for k in metrics:
            ref = [d2[l][k] for l in d2 if np.isfinite(d2[l][k])]
            m = mad(ref)
            for lab in SAMPLE:
                xf, x2 = full[lab][k], d2[lab][k]
                ratio = xf / x2 if x2 not in (0, None) and np.isfinite(x2) else float("nan")
                z = (xf - x2) / m if m > 0 else float("nan")
                rows.append({"stage": stage, "metric": k, "label": lab, "full": xf, "w1600": x2,
                             "delta": xf - x2, "ratio_full_over_1600": ratio, "mad_1600_40pages": m,
                             "z_delta": z})
    with open(os.path.join(DATA, "comparison_metrics.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["stage", "metric", "label", "full", "w1600", "delta",
                                          "ratio_full_over_1600", "mad_1600_40pages", "z_delta"])
        w.writeheader(); w.writerows(rows)

    # R1 verdict per metric
    r1 = {}
    for stage, metrics in (("stage1", METRICS1), ("stage2", METRICS2)):
        for k in metrics:
            zs = np.array([r["z_delta"] for r in rows if r["stage"] == stage and r["metric"] == k and np.isfinite(r["z_delta"])])
            ratios = [r["ratio_full_over_1600"] for r in rows if r["stage"] == stage and r["metric"] == k]
            r1[k] = {"max_abs_z_delta": float(np.max(np.abs(zs))) if zs.size else None,
                     "median_abs_z_delta": float(np.median(np.abs(zs))) if zs.size else None,
                     "resolution_sensitive": bool((zs.size and (np.max(np.abs(zs)) > 3.5 or np.median(np.abs(zs)) > 1))),
                     "median_ratio": float(np.nanmedian(ratios)) if ratios else None}

    # R2 call sets
    d2c1 = json.load(open(os.path.join(D2, "calls.json")))
    d2c2 = json.load(open(os.path.join(D2, "calls2.json")))
    dc1 = {
        "A1": [x for x in d2c1["A1"] if x["label"] in SAMPLE],
        "A3": [x for x in d2c1["A3"] if x["label"] in SAMPLE],
        "A4": [x["label"] for x in d2c1["A4"] if x["label"] in SAMPLE],
    }
    dc2 = {
        "S2_A1": [x for x in d2c2["A1"] if x["label"] in SAMPLE],
        "S2_A3": [x for x in d2c2["A3"] if x["label"] in SAMPLE],
        "S2_A4": [x for x in d2c2["A4"] if x["label"] in SAMPLE],
    }
    fc = json.load(open(os.path.join(DATA, "calls_full.json")))
    comp = {"R1": r1, "D2_calls_restricted_12pages": {**dc1, **dc2},
            "D6_calls": {"A1": fc["A1"], "A3": fc["A3"], "A4": fc["A4"],
                         "S2_A1": fc["S2_A1"], "S2_A3": fc["S2_A3"], "S2_A4": fc["S2_A4"]},
            "synthetic_flagged": {"D2_A3": d2c1["A3_synthetic_flagged"], "D2_S2_A3": d2c2["A3_synthetic"],
                                  "D6_A3": fc["A3_synthetic_flagged"], "D6_S2_A3": fc["S2_A3_synthetic_flagged"]}}
    # verdict change per family (raw sets, labels only)
    def labs(xs):
        out = set()
        for x in xs:
            if isinstance(x, str):
                out.add(x)
            else:
                out.add((x.get("label"), x.get("metric")))
        return out
    fam = {}
    for famname, d2set, d6set in (("A1", dc1["A1"], fc["A1"]), ("A3", dc1["A3"], fc["A3"]),
                                 ("A4", dc1["A4"], fc["A4"]), ("S2_A1", dc2["S2_A1"], fc["S2_A1"]),
                                 ("S2_A3", dc2["S2_A3"], fc["S2_A3"]), ("S2_A4", dc2["S2_A4"], fc["S2_A4"])):
        a, b = labs(d2set), labs(d6set)
        fam[famname] = {"d2": sorted(map(str, a)), "d6": sorted(map(str, b)), "changed": a != b}
    comp["R2_families"] = fam
    json.dump(comp, open(os.path.join(DATA, "comparison_calls.json"), "w"), indent=1)

    print("R1:")
    for k, v in r1.items():
        print(" ", k, v)
    print("R2 families:")
    for k, v in fam.items():
        print(" ", k, "changed" if v["changed"] else "same", "| d2:", v["d2"][:6], "| d6:", v["d6"][:6])


if __name__ == "__main__":
    main()
