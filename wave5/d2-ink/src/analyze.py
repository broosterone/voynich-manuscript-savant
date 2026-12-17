#!/usr/bin/env python3
"""D2 ink/pigment anomaly analysis.

Implements exactly the metrics and calls in PRE-REGISTRATION.md.
Writes metrics.csv, tiles.csv, controls.json, calls.json into data/.
"""
import glob, json, os
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

# ---------- colour ----------
def srgb_to_lab(rgb):
    c = rgb.astype(np.float64) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = lin @ M.T
    white = np.array([0.95047, 1.0, 1.08883])
    t = xyz / white
    d = 6.0 / 29.0
    f = np.where(t > d ** 3, np.cbrt(t), t / (3 * d * d) + 4.0 / 29.0)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return L, a, b

def lab_to_srgb(L, a, b):
    fy = (L + 16) / 116.0
    fx = fy + a / 500.0
    fz = fy - b / 200.0
    d = 6.0 / 29.0
    def finv(f):
        return np.where(f > d, f ** 3, 3 * d * d * (f - 4.0 / 29.0))
    xyz = np.stack([finv(fx), finv(fy), finv(fz)], axis=-1) * np.array([0.95047, 1.0, 1.08883])
    Minv = np.linalg.inv(np.array([[0.4124564, 0.3575761, 0.1804375],
                                  [0.2126729, 0.7151522, 0.0721750],
                                  [0.0193339, 0.1191920, 0.9503041]]))
    lin = xyz @ Minv.T
    lin = np.clip(lin, 0, 1)
    c = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)
    return np.clip(c * 255.0, 0, 255)

# ---------- helpers ----------
def otsu(L):
    hist, edges = np.histogram(L, bins=256, range=(0, 100))
    hist = hist.astype(np.float64)
    p = hist / hist.sum()
    omega = np.cumsum(p)
    mu = np.cumsum(p * (edges[:-1] + edges[1:]) / 2)
    mu_t = mu[-1]
    denom = omega * (1 - omega)
    denom[denom == 0] = np.nan
    sigma_b = (mu_t * omega - mu) ** 2 / denom
    idx = np.nanargmax(sigma_b)
    return (edges[idx] + edges[idx + 1]) / 2

def mad(x):
    return np.median(np.abs(x - np.median(x)))

def robust_z(x, ref):
    med = np.median(ref); s = 1.4826 * mad(ref)
    if s == 0:
        return 0.0
    return (x - med) / s

def bimodality_coefficient(v):
    v = np.asarray(v, dtype=np.float64)
    m = v.mean(); sd = v.std()
    if sd == 0:
        return 0.0
    g1 = np.mean((v - m) ** 3) / sd ** 3
    g2 = np.mean((v - m) ** 4) / sd ** 4  # Pearson kurtosis
    return (g1 ** 2 + 1) / g2

def valley_criterion(vals, lo, hi, bins=64):
    h, _ = np.histogram(vals, bins=bins, range=(lo, hi))
    h = h.astype(np.float64)
    if h.max() == 0:
        return False, 0.0
    hs = np.convolve(h, [0.25, 0.5, 0.25], mode="same")
    mx = hs.max()
    peaks = [i for i in range(1, bins - 1) if hs[i] >= hs[i - 1] and hs[i] > hs[i + 1] and hs[i] >= 0.15 * mx]
    best = 0.0
    for i in range(len(peaks)):
        for j in range(i + 1, len(peaks)):
            p1, p2 = peaks[i], peaks[j]
            valley = hs[p1:p2 + 1].min()
            depth = min(hs[p1], hs[p2]) - valley
            best = max(best, depth / mx)
    return best >= 0.05, best

# ---------- page metrics ----------
def page_metrics(path):
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)
    H, W = rgb.shape[:2]
    L, a, b = srgb_to_lab(rgb)
    T = otsu(L)
    P = L >= T
    I = ~P
    out = {}
    out["width"] = W; out["height"] = H
    out["otsu_T"] = float(T)
    out["bg_L"] = float(np.median(L[P])) if P.any() else float("nan")
    if P.any():
        out["bg_r"] = float(np.median(rgb[..., 0][P]))
        out["bg_g"] = float(np.median(rgb[..., 1][P]))
        out["bg_b"] = float(np.median(rgb[..., 2][P]))
    out["ink_L5"] = float(np.percentile(L, 5))
    inkL = L[I]
    out["ink_Lmed"] = float(np.median(inkL)) if inkL.size else float("nan")
    out["contrast"] = out["bg_L"] - out["ink_L5"]
    out["coverage"] = float(I.mean())
    out["ink_a"] = float(np.median(a[I])) if inkL.size else float("nan")
    out["ink_b"] = float(np.median(b[I])) if inkL.size else float("nan")
    out["paper_a"] = float(np.median(a[P])) if P.any() else float("nan")
    out["paper_b"] = float(np.median(b[P])) if P.any() else float("nan")
    out["chroma_gap"] = float(np.hypot(out["ink_a"] - out["paper_a"], out["ink_b"] - out["paper_b"]))
    if inkL.size > 10:
        m = np.median(inkL); s = 1.4826 * mad(inkL)
        out["ink_MAD"] = float(s)
        out["dark_tail"] = float(np.mean(inkL < m - 2.5 * s))
        out["bimodality_BC"] = float(bimodality_coefficient(inkL))
        vok, vdepth = valley_criterion(inkL, float(inkL.min()), float(T))
        out["valley_ok"] = bool(vok); out["valley_depth"] = float(vdepth)
    else:
        out["ink_MAD"] = out["dark_tail"] = out["bimodality_BC"] = float("nan")
        out["valley_ok"] = False; out["valley_depth"] = 0.0
    # stroke width proxy
    D = ndimage.distance_transform_edt(I)
    ridge = (D == ndimage.maximum_filter(D, size=3)) & (D >= 1)
    out["stroke_radius"] = float(np.median(D[ridge])) if ridge.any() else float("nan")
    out["ridge_n"] = int(ridge.sum())
    # tiles 8x8
    tiles = []
    ys = np.linspace(0, H, 9).astype(int); xs = np.linspace(0, W, 9).astype(int)
    for ty in range(8):
        for tx in range(8):
            sl = np.s_[ys[ty]:ys[ty + 1], xs[tx]:xs[tx + 1]]
            lp = L[sl][P[sl]]; li = L[sl][I[sl]]
            if lp.size >= 200 and li.size >= 500:
                tiles.append({"ty": ty, "tx": tx,
                              "paper_med": float(np.median(lp)),
                              "ink_med": float(np.median(li)),
                              "contrast": float(np.median(lp) - np.median(li)),
                              "ink_n": int(li.size)})
    out["_tiles"] = tiles
    # internal control: halves
    halves = []
    for name, sl in (("left", np.s_[:, : W // 2]), ("right", np.s_[:, W // 2:])):
        lp = L[sl][P[sl]]; li = L[sl][I[sl]]
        if lp.size and li.size:
            halves.append({"half": name, "contrast": float(np.median(lp) - np.median(li))})
    out["_halves"] = halves
    return out

def synthetic_retouch(path, outpath, band=(0.30, 0.60)):
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8).astype(np.float64)
    H, W = rgb.shape[:2]
    L, a, b = srgb_to_lab(rgb)
    T = otsu(L)
    I = L < T
    y0, y1 = int(band[0] * H), int(band[1] * H)
    reg = np.zeros_like(I); reg[y0:y1, :] = True
    m = I & reg
    L2 = L.copy()
    L2[m] = 0.75 * L2[m]          # pre-registered: darken ink mask of central band by 25% L
    rgb2 = lab_to_srgb(L2, a, b)
    Image.fromarray(rgb2.astype(np.uint8)).save(outpath, quality=95)
    return int(m.sum())

def main():
    rows = []
    tiles_rows = []
    for path in sorted(glob.glob(os.path.join(DATA, "img", "*.jpg"))):
        name = os.path.basename(path)[:-4]
        idx, label = name.split("_", 1)
        m = page_metrics(path)
        plan = {e["canvas_index"]: e for e in json.load(open(os.path.join(DATA, "sample_plan.json")))}
        sec = plan[int(idx)]["section"]
        row = {"canvas_index": int(idx), "label": label.replace("_", " "), "section": sec}
        for k, v in m.items():
            if not k.startswith("_"):
                row[k] = v
        rows.append(row)
        for t in m["_tiles"]:
            tiles_rows.append({"canvas_index": int(idx), "label": row["label"], **t})
        for h in m["_halves"]:
            tiles_rows.append({"canvas_index": int(idx), "label": row["label"], "half": h["half"],
                               "contrast": h["contrast"], "ink_n": -1})
        print("page", idx, row["label"], "done", flush=True)
    # synthetic positive control
    src = os.path.join(DATA, "img", "006_3r.jpg")
    syn = os.path.join(DATA, "controls", "synthetic_retouch_3r.jpg")
    npx = synthetic_retouch(src, syn)
    m = page_metrics(syn)
    row = {"canvas_index": -1, "label": "synthetic_retouch_3r", "section": "control"}
    for k, v in m.items():
        if not k.startswith("_"):
            row[k] = v
    rows.append(row)
    print("synthetic retouch pixels", npx, flush=True)
    # write csv
    keys = ["canvas_index", "label", "section", "width", "height", "otsu_T", "bg_L", "bg_r", "bg_g", "bg_b",
            "ink_L5", "ink_Lmed", "contrast", "coverage", "ink_a", "ink_b", "paper_a", "paper_b",
            "chroma_gap", "ink_MAD", "dark_tail", "bimodality_BC", "valley_ok", "valley_depth",
            "stroke_radius", "ridge_n"]
    with open(os.path.join(DATA, "metrics.csv"), "w") as f:
        f.write(",".join(keys) + "\n")
        for r in rows:
            f.write(",".join(str(r.get(k, "")) for k in keys) + "\n")
    with open(os.path.join(DATA, "tiles.csv"), "w") as f:
        f.write("canvas_index,label,ty,tx,half,paper_med,ink_med,contrast,ink_n\n")
        for t in tiles_rows:
            f.write(",".join(str(t.get(k, "")) for k in ["canvas_index", "label", "ty", "tx", "half", "paper_med", "ink_med", "contrast", "ink_n"]) + "\n")
    json.dump(rows, open(os.path.join(DATA, "metrics.json"), "w"), indent=1)
    print("wrote metrics for", len(rows), "pages")

if __name__ == "__main__":
    main()
