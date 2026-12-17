#!/usr/bin/env python3
"""Apply the pre-registered anomaly calls A1-A4 and controls C1-C5."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import page_metrics, mad

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

METRICS = ["ink_L5", "contrast", "stroke_radius", "coverage", "ink_b"]

def main():
    rows = json.load(open(os.path.join(DATA, "metrics.json")))
    real = [r for r in rows if r["section"] != "control"]
    syn = [r for r in rows if r["label"] == "synthetic_retouch_3r"][0]
    by_idx = {r["canvas_index"]: r for r in real}

    # ---- C1/C2 controls ----
    ctrl = {}
    for f in sorted(os.listdir(os.path.join(DATA, "controls"))):
        if not f.endswith(".jpg") or f.startswith("synthetic"):
            continue
        idx = int(f.split("_")[0])
        m = page_metrics(os.path.join(DATA, "controls", f))
        ctrl[f] = {"canvas_index": idx, "metrics": m}
        base = by_idx[idx]
        diffs = {k: abs(m[k] - base[k]) for k in METRICS}
        ctrl[f]["abs_diff_vs_main"] = diffs
        print("CONTROL", f, {k: round(v, 3) for k, v in diffs.items()})
    # only height1600 repeats define the noise floor (C1); width1200 reported separately (C2)
    noise = {k: max(v["abs_diff_vs_main"][k] for kk, v in ctrl.items() if "height1600" in kk) for k in METRICS}
    print("NOISE FLOOR", {k: round(v, 3) for k, v in noise.items()})
    json.dump({"controls": ctrl, "noise_floor": noise}, open(os.path.join(DATA, "controls.json"), "w"), indent=1)

    # ---- A1 page outliers ----
    a1 = []
    for r in real:
        for k in METRICS:
            vals = [x[k] for x in real if x["canvas_index"] != r["canvas_index"]]
            z = (r[k] - np.median(vals)) / (1.4826 * mad(vals)) if mad(vals) > 0 else 0.0
            dev = abs(r[k] - np.median(vals))
            if abs(z) > 3.5 and dev > 3 * noise[k]:
                a1.append({"label": r["label"], "section": r["section"], "metric": k,
                           "value": r[k], "z": float(z), "dev": float(dev),
                           "noise_floor": noise[k], "bg_L": r["bg_L"]})
    print("\nA1 CALLS:", json.dumps(a1, indent=1) if a1 else "none")

    # ---- A2 section pigment difference ----
    sections = {}
    for r in real:
        sections.setdefault(r["section"], []).append(r)
    a2 = []
    all_a = [r["ink_a"] for r in real]; all_b = [r["ink_b"] for r in real]
    for sec, rs in sections.items():
        if len(rs) < 4:
            continue
        for k, allv in (("ink_a", all_a), ("ink_b", all_b)):
            z = (np.median([x[k] for x in rs]) - np.median(allv)) / (1.4826 * mad(allv)) if mad(allv) > 0 else 0.0
            a2.append({"section": sec, "n": len(rs), "metric": k,
                       "section_median": float(np.median([x[k] for x in rs])),
                       "global_median": float(np.median(allv)), "z": float(z),
                       "call": bool(abs(z) > 2.5)})
    print("\nA2 (|z|>2.5):")
    for x in a2:
        print(" ", x["section"], x["metric"], "z=%.2f" % x["z"], "CALL" if x["call"] else "")

    # ---- A3 retouching ----
    F = np.array([r["dark_tail"] for r in real])
    thr = np.median(F) + 3 * mad(F)
    a3 = []
    for r in real:
        call = r["dark_tail"] > thr and r["bimodality_BC"] > 0.555 and r["valley_ok"]
        if call:
            a3.append({"label": r["label"], "section": r["section"], "dark_tail": r["dark_tail"],
                       "BC": r["bimodality_BC"], "valley_depth": r["valley_depth"]})
    syn_call = (syn["dark_tail"] > thr and syn["bimodality_BC"] > 0.555 and syn["valley_ok"])
    print("\nA3 threshold F>%.4f; calls:" % thr, a3 if a3 else "none")
    print("A3 positive control (synthetic retouch): F=%.4f BC=%.3f valley=%s -> %s" % (
        syn["dark_tail"], syn["bimodality_BC"], syn["valley_ok"], "FLAGGED" if syn_call else "NOT FLAGGED (A3 insensitive)"))

    # ---- A4 tile anomalies ----
    tiles = []
    import csv
    with open(os.path.join(DATA, "tiles.csv")) as f:
        for row in csv.DictReader(f):
            if row["half"] in ("", "None"):
                tiles.append({"canvas_index": int(row["canvas_index"]), "label": row["label"],
                              "ty": int(row["ty"]), "tx": int(row["tx"]),
                              "contrast": float(row["contrast"]), "ink_n": int(row["ink_n"])})
    a4 = []
    by_page = {}
    for t in tiles:
        by_page.setdefault(t["canvas_index"], []).append(t)
    for idx, ts in by_page.items():
        c = np.array([t["contrast"] for t in ts])
        if len(c) < 5:
            continue
        med = np.median(c); s = 1.4826 * mad(c)
        if s == 0:
            continue
        mad_dev = np.median(np.abs(c - med))
        flagged = []
        for t in ts:
            z = (t["contrast"] - med) / s
            if abs(z) > 4 and abs(t["contrast"] - med) > 3 * mad_dev:
                flagged.append({"ty": t["ty"], "tx": t["tx"], "z": float(z)})
        if len(flagged) >= 5:
            a4.append({"canvas_index": idx, "label": ts[0]["label"], "n_flagged": len(flagged), "tiles": flagged})
    print("\nA4 tile-anomaly pages:", json.dumps([{k: v for k, v in x.items() if k != "tiles"} for x in a4], indent=1) if a4 else "none")

    # ---- C4 halves ----
    halves = []
    with open(os.path.join(DATA, "tiles.csv")) as f:
        for row in csv.DictReader(f):
            if row["half"] not in ("", "None"):
                halves.append(row)
    n_flag = 0; n_tot = 0
    for idx, ts in by_page.items():
        c = np.array([t["contrast"] for t in ts])
        med = np.median(c); s = 1.4826 * mad(c)
        for h in [h for h in halves if int(h["canvas_index"]) == idx]:
            n_tot += 1
            if s > 0 and abs((float(h["contrast"]) - med) / s) > 4:
                n_flag += 1
    print("\nC4 halves flagged |z|>4: %d/%d" % (n_flag, n_tot))

    json.dump({"A1": a1, "A2": a2, "A3": a3, "A3_synthetic_flagged": bool(syn_call),
               "A4": a4, "C4_halves": [n_flag, n_tot]},
              open(os.path.join(DATA, "calls.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
