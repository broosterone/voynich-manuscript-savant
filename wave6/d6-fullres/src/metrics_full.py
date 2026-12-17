#!/usr/bin/env python3
"""D6: full-resolution repetition of the D2 stage-1 and stage-2 metrics,
plus the pre-registered illumination variants (local background field, flat-field Otsu).

Implements exactly the definitions in PRE-REGISTRATION.md (D6).
Writes data/metrics_full.json, data/metrics2_full.json, data/arrays.npz (compressed).
"""
import glob, json, os, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
SECTION = {"3r": "herbal", "40v": "herbal", "67r": "astronomical", "68r": "astronomical",
           "71r": "zodiac", "73v": "zodiac", "75v": "balneological", "82v": "balneological",
           "93v": "pharmaceutical", "95v": "pharmaceutical", "104r": "recipes", "116r": "recipes"}

# ---------- colour (same as D2) ----------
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
    lin = np.clip(xyz @ Minv.T, 0, 1)
    c = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)
    return np.clip(c * 255.0, 0, 255)

# ---------- helpers (same as D2) ----------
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
    return float(np.median(np.abs(x - np.median(x))))

def bimodality_coefficient(v):
    v = np.asarray(v, dtype=np.float64)
    m = v.mean(); sd = v.std()
    if sd == 0:
        return 0.0
    g1 = np.mean((v - m) ** 3) / sd ** 3
    g2 = np.mean((v - m) ** 4) / sd ** 4
    return float((g1 ** 2 + 1) / g2)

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
    return bool(best >= 0.05), float(best)

# ---------- stage-2 GMM (same as D2) ----------
def logpdf(x, mu, var):
    return -0.5 * (np.log(2 * np.pi * var) + (x - mu) ** 2 / var)

def fit1(x):
    mu = x.mean(); var = max(x.var(), 1e-6)
    return logpdf(x, mu, var).sum(), 2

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

# ---------- illumination field ----------
def paper_field(L, P, H, W, ngrid=16):
    ys = np.linspace(0, H, ngrid + 1).astype(int)
    xs = np.linspace(0, W, ngrid + 1).astype(int)
    grid = np.full((ngrid, ngrid), np.nan)
    for ty in range(ngrid):
        for tx in range(ngrid):
            sl = np.s_[ys[ty]:ys[ty + 1], xs[tx]:xs[tx + 1]]
            lp = L[sl][P[sl]]
            if lp.size >= 200:
                grid[ty, tx] = np.median(lp)
    g = np.median(grid[np.isfinite(grid)])
    grid = np.where(np.isfinite(grid), grid, g)
    # bilinear interpolation of tile-centre values to pixel grid
    cy = (ys[:-1] + ys[1:]) / 2.0
    cx = (xs[:-1] + xs[1:]) / 2.0
    yy = np.interp(np.arange(H), cy, np.arange(ngrid))
    xx = np.interp(np.arange(W), cx, np.arange(ngrid))
    y0 = np.floor(yy).astype(int); y1 = np.minimum(y0 + 1, ngrid - 1); fy = yy - y0
    x0 = np.floor(xx).astype(int); x1 = np.minimum(x0 + 1, ngrid - 1); fx = xx - x0
    top = grid[y0][:, x0] * (1 - fx)[None, :] + grid[y0][:, x1] * fx[None, :]
    bot = grid[y1][:, x0] * (1 - fx)[None, :] + grid[y1][:, x1] * fx[None, :]
    B = top * (1 - fy)[:, None] + bot * fy[:, None]
    return B, grid, float(g)

# ---------- per-page ----------
def page_metrics(path):
    t0 = time.time()
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)
    H, W = rgb.shape[:2]
    L, a, b = srgb_to_lab(rgb)
    T = otsu(L)
    P = L >= T
    I = ~P
    out = {"width": int(W), "height": int(H), "otsu_T": float(T)}
    out["bg_L"] = float(np.median(L[P]))
    out["bg_r"] = float(np.median(rgb[..., 0][P]))
    out["bg_g"] = float(np.median(rgb[..., 1][P]))
    out["bg_b"] = float(np.median(rgb[..., 2][P]))
    out["ink_L5"] = float(np.percentile(L, 5))
    inkL = L[I]
    out["ink_Lmed"] = float(np.median(inkL))
    out["contrast"] = out["bg_L"] - out["ink_L5"]
    out["coverage"] = float(I.mean())
    out["ink_a"] = float(np.median(a[I]))
    out["ink_b"] = float(np.median(b[I]))
    out["paper_a"] = float(np.median(a[P]))
    out["paper_b"] = float(np.median(b[P]))
    out["chroma_gap"] = float(np.hypot(out["ink_a"] - out["paper_a"], out["ink_b"] - out["paper_b"]))
    m = np.median(inkL); s = 1.4826 * mad(inkL)
    out["ink_MAD"] = float(s)
    out["dark_tail"] = float(np.mean(inkL < m - 2.5 * s))
    out["bimodality_BC"] = bimodality_coefficient(inkL)
    vok, vdepth = valley_criterion(inkL, float(inkL.min()), float(T))
    out["valley_ok"] = bool(vok); out["valley_depth"] = float(vdepth)
    D = ndimage.distance_transform_edt(I)
    ridge = (D == ndimage.maximum_filter(D, size=3)) & (D >= 1)
    out["stroke_radius"] = float(np.median(D[ridge])) if ridge.any() else float("nan")
    out["ridge_n"] = int(ridge.sum())
    del D, ridge

    # ---- stage 2 ----
    bg = out["bg_L"]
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
    out["ridge25_n"] = int(ridge.sum())
    del D, ridge
    inkL2 = L[ink]
    out["BC25"] = bimodality_coefficient(inkL2)
    vok, vdepth = valley_criterion(inkL2, 0.0, bg - 25)
    out["valley25"] = bool(vok); out["valley_depth25"] = float(vdepth)
    out["dBIC"], diag = dbic(inkL2)
    out["gmm_w"], out["gmm_mu1"], out["gmm_mu2"] = map(float, diag)
    out["dBIC_paper"], _ = dbic(L[P])

    # ---- illumination field and variants ----
    B, grid, gmed = paper_field(L, P, H, W)
    out["bg_field_min"] = float(B.min()); out["bg_field_max"] = float(B.max())
    out["bg_field_range"] = float(B.max() - B.min())
    out["bg_field_grad_topbot"] = float(np.median(B[: H // 3]) - np.median(B[-H // 3:]))
    ink_loc = L < B - 25
    deep_loc = L < B - 45
    wash_loc = (L >= B - 45) & (L < B - 25)
    out["cov25_loc"] = float(ink_loc.mean())
    out["deep_frac_loc"] = float(deep_loc.sum() / max(ink_loc.sum(), 1))
    out["wash_db_loc"] = float(np.median(b[wash_loc]) - out["paper_b"]) if wash_loc.any() else float("nan")
    Lflat = L - B + gmed
    Tflat = otsu(Lflat)
    Pflat = Lflat >= Tflat
    Iflat = ~Pflat
    out["otsu_T_flat"] = float(Tflat)
    out["coverage_flat"] = float(Iflat.mean())
    out["ink_L5_flat"] = float(np.percentile(Lflat, 5))
    out["contrast_flat"] = float(np.median(Lflat[Pflat]) - out["ink_L5_flat"])
    D = ndimage.distance_transform_edt(Iflat)
    ridge = (D == ndimage.maximum_filter(D, size=3)) & (D >= 1)
    out["stroke_radius_flat"] = float(np.median(D[ridge])) if ridge.any() else float("nan")
    del D, ridge, Iflat, Pflat, Lflat

    # ---- tiles (8x8, as D2) ----
    tiles = []
    ys = np.linspace(0, H, 9).astype(int); xs = np.linspace(0, W, 9).astype(int)
    for ty in range(8):
        for tx in range(8):
            sl = np.s_[ys[ty]:ys[ty + 1], xs[tx]:xs[tx + 1]]
            lp = L[sl][P[sl]]; li = L[sl][I[sl]]
            if lp.size >= 200 and li.size >= 500:
                tiles.append({"ty": ty, "tx": tx, "paper_med": float(np.median(lp)),
                              "ink_med": float(np.median(li)),
                              "contrast": float(np.median(lp) - np.median(li)),
                              "ink_n": int(li.size)})
    out["_tiles"] = tiles
    halves = []
    for name, sl in (("left", np.s_[:, : W // 2]), ("right", np.s_[:, W // 2:])):
        lp = L[sl][P[sl]]; li = L[sl][I[sl]]
        halves.append({"half": name, "contrast": float(np.median(lp) - np.median(li))})
    out["_halves"] = halves

    # ---- background tiles for bg_tile_sd / bg_grad (8x8, as D2) ----
    tmed = np.array([t["paper_med"] for t in tiles])
    out["bg_tile_sd"] = float(1.4826 * mad(tmed))
    out["bg_grad"] = float(np.median(tmed[::8]) - np.median(tmed[7::8]))

    # ---- compressed arrays: histograms of L over ink/wash/deep/paper, field grid ----
    arrs = {
        "hist_ink": np.histogram(L[I], bins=256, range=(0, 100))[0].astype(np.int64),
        "hist_wash": np.histogram(L[wash], bins=256, range=(0, 100))[0].astype(np.int64),
        "hist_deep": np.histogram(L[deep], bins=256, range=(0, 100))[0].astype(np.int64),
        "hist_paper": np.histogram(L[P], bins=256, range=(0, 100))[0].astype(np.int64),
        "field16": grid.astype(np.float32),
    }
    out["_arrays"] = arrs
    out["seconds"] = round(time.time() - t0, 1)
    return out

# ---------- synthetic retouch (exactly D2, plus halo variant) ----------
def synthetic_retouch(path, outpath, band=(0.30, 0.60), halo=False):
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8).astype(np.float64)
    H, W = rgb.shape[:2]
    L, a, b = srgb_to_lab(rgb)
    T = otsu(L)
    I = L < T
    y0, y1 = int(band[0] * H), int(band[1] * H)
    reg = np.zeros_like(I); reg[y0:y1, :] = True
    m = I & reg
    L2 = L.copy()
    L2[m] = 0.75 * L2[m]
    if halo:
        h = (~I) & reg
        L2[h] = np.minimum(100.0, L2[h] + 5.0)
    rgb2 = lab_to_srgb(L2, a, b)
    Image.fromarray(rgb2.astype(np.uint8)).save(outpath, quality=95)
    return int(m.sum())

# ---------- codec control ----------
def reencode(src, dst, quality=90):
    im = Image.open(src).convert("RGB")
    im.save(dst, quality=quality)
    return os.path.getsize(dst)

# ---------- main ----------
def main():
    idx = json.load(open(os.path.join(DATA, "download_index.json")))
    rows, rows2, arrays = [], [], {}
    for name in sorted(idx):
        path = os.path.join(DATA, "img", name)
        stem = name[:-4]
        meta = idx[name]
        print("page", stem, meta["native_width"], "x", meta["native_height"], flush=True)
        m = page_metrics(path)
        arrays.update({f"{stem}__{k}": v for k, v in m.pop("_arrays").items()})
        tiles = m.pop("_tiles"); halves = m.pop("_halves")
        row = {"canvas_index": meta["canvas_index"], "label": meta["label"], "section": SECTION[meta["label"]], **m}
        rows.append(row)
        for t in tiles:
            rows2.append({"canvas_index": meta["canvas_index"], "label": meta["label"], "ty": t["ty"], "tx": t["tx"],
                          "paper_med": t["paper_med"], "ink_med": t["ink_med"], "contrast": t["contrast"], "ink_n": t["ink_n"], "half": ""})
        for h in halves:
            rows2.append({"canvas_index": meta["canvas_index"], "label": meta["label"], "ty": "", "tx": "", "paper_med": "", "ink_med": "",
                          "contrast": h["contrast"], "ink_n": -1, "half": h["half"]})
        print("  done in", row["seconds"], "s", flush=True)
    # controls: synthetic retouch at full resolution
    src = os.path.join(DATA, "img", "006_3r.jpg")
    for tag, halo in (("synthetic_retouch_3r_full.jpg", False), ("synthetic_retouch_3r_full_halo.jpg", True)):
        dst = os.path.join(DATA, "controls", tag)
        npx = synthetic_retouch(src, dst, halo=halo)
        m = page_metrics(dst)
        arrays.update({f"{tag[:-4]}__{k}": v for k, v in m.pop("_arrays").items()})
        m.pop("_tiles"); m.pop("_halves")
        rows.append({"canvas_index": -1, "label": tag[:-4], "section": "control", **m})
        print(tag, "pixels", npx, flush=True)
    # codec control
    dst = os.path.join(DATA, "controls", "006_3r_q90.jpg")
    nbytes = reencode(src, dst, 90)
    m = page_metrics(dst)
    arrays.update({f"006_3r_q90__{k}": v for k, v in m.pop("_arrays").items()})
    m.pop("_tiles"); m.pop("_halves")
    rows.append({"canvas_index": -1, "label": "006_3r_q90", "section": "control", **m})
    print("codec control bytes", nbytes, flush=True)

    json.dump(rows, open(os.path.join(DATA, "metrics_full.json"), "w"), indent=1)
    json.dump(rows2, open(os.path.join(DATA, "tiles_full.json"), "w"), indent=1)
    np.savez_compressed(os.path.join(DATA, "arrays.npz"), **arrays)
    print("wrote", len(rows), "rows, arrays:", len(arrays))

if __name__ == "__main__":
    main()
