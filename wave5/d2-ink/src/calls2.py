#!/usr/bin/env python3
"""Stage-2 pre-registered calls and controls."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage2 import metrics2, METRICS
from analyze import mad

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

def rz(x, ref):
    s = 1.4826 * mad(ref)
    return (x - np.median(ref)) / s if s > 0 else 0.0

def main():
    rows = json.load(open(os.path.join(DATA, "metrics2.json")))
    real = [r for r in rows if r["section"] != "control"]
    syn = [r for r in rows if r["label"] == "synthetic_retouch_3r"][0]
    by_idx = {r["canvas_index"]: r for r in real}
    # C1 controls
    ctrl = {}
    for f in sorted(os.listdir(os.path.join(DATA, "controls"))):
        if not f.endswith(".jpg") or f.startswith("synthetic"):
            continue
        idx = int(f.split("_")[0])
        m = metrics2(os.path.join(DATA, "controls", f))
        ctrl[f] = {"abs_diff": {k: abs(m[k] - by_idx[idx][k]) for k in METRICS}}
        print("CTRL", f, {k: round(v, 3) for k, v in ctrl[f]["abs_diff"].items()})
    noise = {k: max(v["abs_diff"][k] for kk, v in ctrl.items() if "height1600" in kk) for k in METRICS}
    print("NOISE", {k: round(v, 3) for k, v in noise.items()})
    # S2-A1
    a1 = []
    for r in real:
        for k in METRICS:
            ref = [x[k] for x in real if x["canvas_index"] != r["canvas_index"]]
            z = rz(r[k], ref); dev = abs(r[k] - np.median(ref))
            if abs(z) > 3.5 and dev > 3 * noise[k]:
                a1.append({"label": r["label"], "section": r["section"], "metric": k,
                           "value": round(r[k], 3), "z": round(float(z), 2), "dev": round(float(dev), 3)})
    print("\nS2-A1:", json.dumps(a1, indent=1) if a1 else "none")
    # S2-A2
    sections = {}
    for r in real:
        sections.setdefault(r["section"], []).append(r)
    a2 = []
    for k in ("wash_db", "wash_da"):
        allv = [r[k] for r in real]
        for sec, rs in sections.items():
            if len(rs) < 4:
                continue
            z = rz(np.median([x[k] for x in rs]), allv)
            a2.append({"section": sec, "metric": k, "n": len(rs),
                       "median": round(float(np.median([x[k] for x in rs])), 2),
                       "global": round(float(np.median(allv)), 2), "z": round(float(z), 2),
                       "call": bool(abs(z) > 2.5)})
    print("\nS2-A2:")
    for x in a2:
        print(" ", x["section"], x["metric"], "z=%.2f" % x["z"], "CALL" if x["call"] else "")
    # S2-A3
    df = np.array([r["deep_frac"] for r in real])
    thr = np.median(df) + 3 * mad(df)
    a3 = [{"label": r["label"], "section": r["section"], "dBIC": round(r["dBIC"], 1),
           "valley": r["valley25"], "deep_frac": round(r["deep_frac"], 3)}
          for r in real if r["dBIC"] > 10 and r["valley25"] and r["deep_frac"] > thr]
    syn_ok = syn["dBIC"] > 10 and syn["valley25"] and syn["deep_frac"] > thr
    print("\nS2-A3 deep_frac threshold %.4f" % thr)
    print(" calls:", a3 if a3 else "none")
    print(" positive control: dBIC=%.1f valley=%s deep_frac=%.3f -> %s" % (
        syn["dBIC"], syn["valley25"], syn["deep_frac"], "FLAGGED" if syn_ok else "NOT FLAGGED (insensitive)"))
    # S2-A4
    a4 = []
    for r in real:
        ref = [x["bg_tile_sd"] for x in real if x["canvas_index"] != r["canvas_index"]]
        z = rz(r["bg_tile_sd"], ref)
        if abs(z) > 3.5:
            a4.append({"label": r["label"], "section": r["section"], "bg_tile_sd": round(r["bg_tile_sd"], 2), "z": round(float(z), 2)})
    print("\nS2-A4:", a4 if a4 else "none")
    # C3 paper dBIC
    bad_paper = [r["label"] for r in real if r["dBIC_paper"] > 10]
    print("\nC3 paper dBIC>10:", bad_paper if bad_paper else "none (paper is one population everywhere)")
    print(" paper dBIC median %.1f max %.1f" % (np.median([r["dBIC_paper"] for r in real]), max(r["dBIC_paper"] for r in real)))
    # C4 illumination
    from math import isnan
    xs = [(r["deep_frac"], r["bg_L"]) for r in real if not isnan(r["deep_frac"])]
    x = np.array([p[0] for p in xs]); y = np.array([p[1] for p in xs])
    r_pearson = float(np.corrcoef(x, y)[0, 1])
    print("C4 corr(deep_frac, bg_L) = %.2f -> %s" % (r_pearson, "CONFOUNDED" if abs(r_pearson) > 0.5 else "no strong confounding"))
    # section medians of all stage-2 metrics
    print("\nSection medians:")
    for sec in ["herbal", "astronomical", "zodiac", "balneological", "pharmaceutical", "recipes", "rosettes-foldout"]:
        rs = [r for r in real if r["section"] == sec]
        if not rs:
            continue
        line = sec + " (n=%d): " % len(rs) + ", ".join("%s=%.2f" % (k, np.median([r[k] for r in rs])) for k in
              ["bg_L", "wash_db", "wash_da", "deep_frac", "cov25", "stroke_radius25", "dBIC", "bg_tile_sd"])
        print(" ", line)
    json.dump({"A1": a1, "A2": a2, "A3": a3, "A3_synthetic": bool(syn_ok), "A4": a4,
               "noise": noise, "controls": ctrl, "C3_paper_dbic_gt10": bad_paper, "C4_corr": r_pearson},
              open(os.path.join(DATA, "calls2.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
