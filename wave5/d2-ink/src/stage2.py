#!/usr/bin/env python3
"""Stage 2: fixed-contrast ink metrics, per PRE-REGISTRATION-2.md."""
import csv, glob, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import srgb_to_lab, otsu, mad, valley_criterion, bimodality_coefficient, synthetic_retouch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
METRICS = ["wash_b", "deep_frac", "stroke_radius25", "cov25", "bg_tile_sd"]

def logpdf(x, mu, var):
    return -0.5 * (np.log(2 * np.pi * var) + (x - mu) ** 2 / var)

def fit1(x):
    mu = x.mean(); var = max(x.var(), 1e-6)
    ll = logpdf(x, mu, var).sum()
    return ll, 2

def fit2(x, iters=300):
    q25, q75 = np.percentile(x, [25, 75])
    mu1, mu2 = q25, q75
    v1 = v2 = max(x.var() * 0.5, 1.0)
    w = 0.5
    n = len(x)
    for _ in range(iters):
        p1 = w * np.exp(logpdf(x, mu1, v1))
        p2 = (1 - w) * np.exp(logpdf(x, mu2, v2))
        s = p1 + p2 + 1e-300
        r = p1 / s
        n1 = r.sum(); n2 = n - n1
        if n1 < 10 or n2 < 10:
            return -np.inf, 5, (w, mu1, mu2)
        w = n1 / n
        mu1 = (r * x).sum() / n1
        mu2 = ((1 - r) * x).sum() / n2
        v1 = max((r * (x - mu1) ** 2).sum() / n1, 1.0)
        v2 = max(((1 - r) * (x - mu2) ** 2).sum() / n2, 1.0)
    ll = np.log(np.exp(logpdf(x, mu1, v1)) * w + np.exp(logpdf(x, mu2, v2)) * (1 - w) + 1e-300).sum()
    return ll, 5, (w, mu1, mu2)

def dbic(x, seed=42, nmax=100000):
    if len(x) > nmax:
        rng = np.random.default_rng(seed)
        x = x[rng.choice(len(x), nmax, replace=False)]
    ll1, k1 = fit1(x)
    ll2, k2, diag = fit2(x)
    n = len(x)
    return float((-2 * ll1 + k1 * np.log(n)) - (-2 * ll2 + k2 * np.log(n))), diag

def metrics2(path):
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)
    H, W = rgb.shape[:2]
    L, a, b = srgb_to_lab(rgb)
    T = otsu(L)
    P = L >= T
    bg = float(np.median(L[P]))
    out = {"bg_L": bg, "paper_a": float(np.median(a[P])), "paper_b": float(np.median(b[P]))}
    ink = L < bg - 25
    wash = (L >= bg - 45) & (L < bg - 25)
    deep = L < bg - 45
    out["cov25"] = float(ink.mean())
    out["deep_frac"] = float(deep.sum() / max(ink.sum(), 1))
    out["wash_a"] = float(np.median(a[wash])); out["wash_b"] = float(np.median(b[wash]))
    out["wash_da"] = out["wash_a"] - out["paper_a"]
    out["wash_db"] = out["wash_b"] - out["paper_b"]
    out["wash_n"] = int(wash.sum())
    D = ndimage.distance_transform_edt(ink)
    ridge = (D == ndimage.maximum_filter(D, size=3)) & (D >= 1)
    out["stroke_radius25"] = float(np.median(D[ridge])) if ridge.any() else float("nan")
    inkL = L[ink]
    out["BC25"] = float(bimodality_coefficient(inkL))
    vok, vdepth = valley_criterion(inkL, 0.0, bg - 25)
    out["valley25"] = bool(vok); out["valley_depth25"] = float(vdepth)
    out["dBIC"], diag = dbic(inkL)
    out["gmm_w"], out["gmm_mu1"], out["gmm_mu2"] = map(float, diag)
    paperL = L[P]
    out["dBIC_paper"], _ = dbic(paperL)
    # background tiles
    ys = np.linspace(0, H, 9).astype(int); xs = np.linspace(0, W, 9).astype(int)
    tmed = []
    for ty in range(8):
        for tx in range(8):
            sl = np.s_[ys[ty]:ys[ty + 1], xs[tx]:xs[tx + 1]]
            lp = L[sl][P[sl]]
            if lp.size >= 200:
                tmed.append(float(np.median(lp)))
    tmed = np.array(tmed)
    out["bg_tile_sd"] = float(1.4826 * mad(tmed))
    top = np.median(tmed[::8]); bot = np.median(tmed[7::8])
    out["bg_grad"] = float(top - bot)
    return out

def main():
    plan = {e["canvas_index"]: e for e in json.load(open(os.path.join(DATA, "sample_plan.json")))}
    rows = []
    for path in sorted(glob.glob(os.path.join(DATA, "img", "*.jpg"))):
        name = os.path.basename(path)[:-4]
        idx, label = name.split("_", 1)
        m = metrics2(path)
        sec = plan[int(idx)]["section"]
        rows.append({"canvas_index": int(idx), "label": label.replace("_", " "), "section": sec, **m})
        print("page", idx, label, "done", flush=True)
    # positive control
    syn = os.path.join(DATA, "controls", "synthetic_retouch_3r.jpg")
    synthetic_retouch(os.path.join(DATA, "img", "006_3r.jpg"), syn)
    m = metrics2(syn)
    rows.append({"canvas_index": -1, "label": "synthetic_retouch_3r", "section": "control", **m})
    keys = ["canvas_index", "label", "section", "bg_L", "paper_a", "paper_b", "cov25", "deep_frac",
            "wash_a", "wash_b", "wash_da", "wash_db", "wash_n", "stroke_radius25", "BC25", "valley25",
            "valley_depth25", "dBIC", "gmm_w", "gmm_mu1", "gmm_mu2", "dBIC_paper", "bg_tile_sd", "bg_grad"]
    with open(os.path.join(DATA, "metrics2.csv"), "w") as f:
        f.write(",".join(keys) + "\n")
        for r in rows:
            f.write(",".join(str(r.get(k, "")) for k in keys) + "\n")
    json.dump(rows, open(os.path.join(DATA, "metrics2.json"), "w"), indent=1)
    print("wrote", len(rows), "rows")

if __name__ == "__main__":
    main()
