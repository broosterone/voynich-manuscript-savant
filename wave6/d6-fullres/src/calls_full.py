#!/usr/bin/env python3
"""D6: apply the D2 pre-registered calls A1-A4 and S2-A1..A4 at full resolution,
plus the pre-registered illumination variants. Writes data/calls_full.json."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metrics_full import mad

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

METRICS1 = ["ink_L5", "contrast", "stroke_radius", "coverage", "ink_b"]
METRICS2 = ["wash_b", "deep_frac", "stroke_radius25", "cov25", "bg_tile_sd"]
METRICS2_LOC = ["wash_db_loc", "deep_frac_loc", "cov25_loc"]

def rz(x, ref):
    s = 1.4826 * mad(ref)
    return (x - np.median(ref)) / s if s > 0 else 0.0

def main():
    rows = json.load(open(os.path.join(DATA, "metrics_full.json")))
    real = [r for r in rows if r["section"] != "control"]
    ctrl = {r["label"]: r for r in rows if r["section"] == "control"}
    base3r = [r for r in real if r["label"] == "3r"][0]

    # ---- C1 noise floor: codec control (repeat fetch was byte-identical) ----
    q = ctrl["006_3r_q90"]
    noise1 = {k: abs(q[k] - base3r[k]) for k in METRICS1}
    noise2 = {k: abs(q[k] - base3r[k]) for k in METRICS2}

    out = {"noise_floor_stage1": noise1, "noise_floor_stage2": noise2}

    # ---- A1 page outliers (stage 1) ----
    a1 = []
    for r in real:
        for k in METRICS1:
            ref = [x[k] for x in real if x["canvas_index"] != r["canvas_index"]]
            if mad(ref) == 0:
                continue
            z = rz(r[k], ref); dev = abs(r[k] - np.median(ref))
            if abs(z) > 3.5 and dev > 3 * noise1[k]:
                a1.append({"label": r["label"], "section": r["section"], "metric": k,
                           "value": r[k], "z": float(z), "dev": float(dev),
                           "noise_floor": noise1[k], "bg_L": r["bg_L"]})
    out["A1"] = a1

    # ---- A2 descriptive only (n=2 per section) ----
    a2 = []
    for k in ("ink_a", "ink_b"):
        allv = [r[k] for r in real]
        for sec in sorted({r["section"] for r in real}):
            rs = [r for r in real if r["section"] == sec]
            a2.append({"section": sec, "metric": k, "n": len(rs),
                       "median": float(np.median([x[k] for x in rs])),
                       "global_median": float(np.median(allv)),
                       "z_descriptive": float(rz(np.median([x[k] for x in rs]), allv))})
    out["A2_descriptive"] = a2

    # ---- A3 retouching (stage 1) ----
    F = np.array([r["dark_tail"] for r in real])
    thr = np.median(F) + 3 * mad(F)
    a3 = [{"label": r["label"], "section": r["section"], "dark_tail": r["dark_tail"],
           "BC": r["bimodality_BC"], "valley_depth": r["valley_depth"]}
          for r in real if r["dark_tail"] > thr and r["bimodality_BC"] > 0.555 and r["valley_ok"]]
    syn_ok = {}
    for tag in ("synthetic_retouch_3r_full", "synthetic_retouch_3r_full_halo"):
        s = ctrl[tag]
        syn_ok[tag] = bool(s["dark_tail"] > thr and s["bimodality_BC"] > 0.555 and s["valley_ok"])
    out["A3"] = a3; out["A3_threshold"] = float(thr); out["A3_synthetic_flagged"] = syn_ok

    # ---- A4 tile anomalies ----
    tiles = json.load(open(os.path.join(DATA, "tiles_full.json")))
    by_page = {}
    for t in tiles:
        if t["half"] == "":
            by_page.setdefault(t["canvas_index"], []).append(t)
    a4 = []
    for idx, ts in by_page.items():
        c = np.array([t["contrast"] for t in ts])
        med = np.median(c); s = 1.4826 * mad(c)
        if s == 0:
            continue
        mad_dev = np.median(np.abs(c - med))
        flagged = [{"ty": t["ty"], "tx": t["tx"], "z": float((t["contrast"] - med) / s)}
                   for t in ts if abs((t["contrast"] - med) / s) > 4 and abs(t["contrast"] - med) > 3 * mad_dev]
        if len(flagged) >= 5:
            a4.append({"canvas_index": idx, "label": ts[0]["label"], "n_flagged": len(flagged)})
    out["A4"] = a4

    # ---- C4 halves ----
    n_flag = n_tot = 0
    for idx, ts in by_page.items():
        c = np.array([t["contrast"] for t in ts])
        med = np.median(c); s = 1.4826 * mad(c)
        for h in [h for h in tiles if h["canvas_index"] == idx and h["half"] != ""]:
            n_tot += 1
            if s > 0 and abs((h["contrast"] - med) / s) > 4:
                n_flag += 1
    out["C4_halves"] = [n_flag, n_tot]

    # ---- S2-A1 ----
    a1s = []
    for r in real:
        for k in METRICS2:
            ref = [x[k] for x in real if x["canvas_index"] != r["canvas_index"]]
            if mad(ref) == 0:
                continue
            z = rz(r[k], ref); dev = abs(r[k] - np.median(ref))
            if abs(z) > 3.5 and dev > 3 * noise2[k]:
                a1s.append({"label": r["label"], "section": r["section"], "metric": k,
                            "value": r[k], "z": float(z), "dev": float(dev), "bg_L": r["bg_L"]})
    out["S2_A1"] = a1s

    # ---- S2-A2 descriptive ----
    a2s = []
    for k in ("wash_db", "wash_da"):
        allv = [r[k] for r in real]
        for sec in sorted({r["section"] for r in real}):
            rs = [r for r in real if r["section"] == sec]
            a2s.append({"section": sec, "metric": k, "n": len(rs),
                        "median": float(np.median([x[k] for x in rs])),
                        "global_median": float(np.median(allv)),
                        "z_descriptive": float(rz(np.median([x[k] for x in rs]), allv))})
    out["S2_A2_descriptive"] = a2s

    # ---- S2-A3 ----
    df = np.array([r["deep_frac"] for r in real])
    thr2 = np.median(df) + 3 * mad(df)
    a3s = [{"label": r["label"], "section": r["section"], "dBIC": r["dBIC"],
            "valley": r["valley25"], "deep_frac": r["deep_frac"]}
           for r in real if r["dBIC"] > 10 and r["valley25"] and r["deep_frac"] > thr2]
    syn2 = {}
    for tag in ("synthetic_retouch_3r_full", "synthetic_retouch_3r_full_halo"):
        s = ctrl[tag]
        syn2[tag] = bool(s["dBIC"] > 10 and s["valley25"] and s["deep_frac"] > thr2)
    out["S2_A3"] = a3s; out["S2_A3_threshold"] = float(thr2); out["S2_A3_synthetic_flagged"] = syn2

    # ---- S2-A4 ----
    out["S2_A4"] = [{"label": r["label"], "bg_tile_sd": r["bg_tile_sd"],
                     "z": float(rz(r["bg_tile_sd"], [x["bg_tile_sd"] for x in real if x["canvas_index"] != r["canvas_index"]]))}
                    for r in real if abs(rz(r["bg_tile_sd"], [x["bg_tile_sd"] for x in real if x["canvas_index"] != r["canvas_index"]])) > 3.5]

    # ---- C3 paper dBIC ----
    out["C3_paper_dbic_gt10"] = [r["label"] for r in real if r["dBIC_paper"] > 10]
    out["C3_paper_dbic_median"] = float(np.median([r["dBIC_paper"] for r in real]))

    # ---- C4 illumination ----
    x = np.array([r["deep_frac"] for r in real]); y = np.array([r["bg_L"] for r in real])
    out["C4_corr_deepfrac_bgL"] = float(np.corrcoef(x, y)[0, 1])

    # ---- illumination variants: local-bg S2-A1 ----
    a1loc = []
    for r in real:
        for k in METRICS2_LOC:
            ref = [x2[k] for x2 in real if x2["canvas_index"] != r["canvas_index"]]
            if mad(ref) == 0:
                continue
            z = rz(r[k], ref)
            if abs(z) > 3.5:
                a1loc.append({"label": r["label"], "metric": k, "value": r[k], "z": float(z)})
    out["S2_A1_local_variant"] = a1loc

    # stage-1 flat-field variant: z of coverage_flat, ink_L5_flat, contrast_flat, stroke_radius_flat
    flat = []
    for r in real:
        for k in ("coverage_flat", "ink_L5_flat", "contrast_flat", "stroke_radius_flat"):
            ref = [x2[k] for x2 in real if x2["canvas_index"] != r["canvas_index"]]
            if mad(ref) == 0:
                continue
            z = rz(r[k], ref)
            if abs(z) > 3.5:
                flat.append({"label": r["label"], "metric": k, "value": r[k], "z": float(z)})
    out["stage1_flat_variant"] = flat

    json.dump(out, open(os.path.join(DATA, "calls_full.json"), "w"), indent=1)
    # console summary
    for k in ("A1", "A3", "A3_synthetic_flagged", "A4", "C4_halves", "S2_A1", "S2_A3",
              "S2_A3_synthetic_flagged", "S2_A4", "C3_paper_dbic_gt10", "C4_corr_deepfrac_bgL",
              "S2_A1_local_variant", "stage1_flat_variant"):
        print(k, json.dumps(out[k])[:600])
    print("noise1", {k: round(v, 4) for k, v in noise1.items()})
    print("noise2", {k: round(v, 4) for k, v in noise2.items()})

if __name__ == "__main__":
    main()
