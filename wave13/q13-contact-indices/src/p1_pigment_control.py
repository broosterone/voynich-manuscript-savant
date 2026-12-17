#!/usr/bin/env python3
"""P1: can the documented K1 pigment continuation at the f33v-f40r fold be recovered?

Pre-registered criteria S1a/S1b/S1c in ../../PRE-REGISTRATION.md.
Input: data/strips/<folio>.jpg inner-edge strips (Yale IIIF, 2026-12-16).
Output: data/p1_results.json (+ printed table).
"""
import json, os
import numpy as np
from PIL import Image

H = 940
VERSOS = ["33v", "34v", "35v", "36v", "37v", "38v", "39v"]
RECTOS = ["34r", "35r", "36r", "37r", "38r", "39r", "40r"]
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "strips")
SEED = 20261216
DYMAX = DXMAX = 30


def load(label):
    im = Image.open(os.path.join(D, label + ".jpg")).convert("RGB")
    w, h = im.size
    return np.asarray(im.resize((max(1, round(w * H / h)), H), Image.BILINEAR))


def masks(rgb):
    a = np.asarray(Image.fromarray(rgb).convert("HSV")).astype(np.int16)
    hh, s, v = a[..., 0], a[..., 1], a[..., 2]
    colour = (s >= 60) & (v >= 40)
    blue = (hh >= 140) & (hh <= 200) & (s >= 60)
    return colour, blue


def dilate(m, r=2):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def prefix(m):
    return np.pad(m.cumsum(0).cumsum(1), ((1, 0), (1, 0)))


def boxsum(P, y0, y1, x0, x1):
    return P[y1, x1] - P[y0, x1] - P[y1, x0] + P[y0, x0]


def best_score(A, B):
    """Cosine overlap maximised over dy,dx in [-30,30]; returns (score, dy, dx)."""
    ha, wa = A.shape
    hb, wb = B.shape
    sh, sw = ha + hb, wa + wb
    FA = np.fft.rfft2(A.astype(np.float64), (sh, sw))
    FB = np.fft.rfft2(B.astype(np.float64), (sh, sw))
    cc = np.fft.irfft2(FA * np.conj(FB), (sh, sw))  # cc[k] = sum A[n] B[n-k]
    cc = np.roll(np.roll(cc, DYMAX, 0), DXMAX, 1)
    PA, PB = prefix(A.astype(np.int64)), prefix(B.astype(np.int64))
    best = (-1.0, 0, 0)
    for dy in range(-DYMAX, DYMAX + 1):
        y0, y1 = max(0, dy), min(ha, ha + dy)
        if y1 <= y0:
            continue
        for dx in range(-DXMAX, DXMAX + 1):
            x0, x1 = max(0, dx), min(wa, wa + dx)
            if x1 <= x0:
                continue
            na = boxsum(PA, y0, y1, x0, x1)
            nb = boxsum(PB, y0 - dy, y1 - dy, x0 - dx, x1 - dx)
            if na == 0 or nb == 0:
                continue
            val = cc[DYMAX + dy, DXMAX + dx] / np.sqrt(na * nb)
            if val > best[0]:
                best = (float(val), int(dy), int(dx))
    return best


def main():
    A, B, meta = {}, {}, {}
    for lab in VERSOS:
        rgb = load(lab)
        c, b = masks(rgb)
        A[lab] = {"colour": dilate(c), "blue": dilate(b)}
        meta[lab] = list(rgb.shape[:2])
    for lab in RECTOS:
        rgb = load(lab)
        c, b = masks(rgb)
        B[lab] = {"colour": dilate(c), "blue": dilate(b)}
        meta[lab] = list(rgb.shape[:2])

    out = {"meta": meta, "pairs": []}
    for kind in ("colour", "blue"):
        for v in VERSOS:
            Av = A[v][kind][:, ::-1]  # flip: u = distance from fold
            for r in RECTOS:
                s, dy, dx = best_score(Av, B[r][kind])
                out["pairs"].append({"mask": kind, "verso": v, "recto": r, "score": s, "dy": dy, "dx": dx})

    # S1c: circular-shift null for the documented pair (33v, 40r), colour mask
    rng = np.random.default_rng(SEED)
    Av = A["33v"]["colour"][:, ::-1]
    Bt = B["40r"]["colour"]
    null = []
    for _ in range(200):
        k = int(rng.integers(1, H))
        null.append(best_score(Av, np.roll(Bt, k, axis=0))[0])
    null = np.array(null)
    true_score = [p for p in out["pairs"] if p["mask"] == "colour" and p["verso"] == "33v" and p["recto"] == "40r"][0]["score"]
    out["s1c"] = {"true_score": true_score, "null_n": 200, "null_q95": float(np.quantile(null, 0.95)),
                  "null_mean": float(null.mean()), "frac_null_ge_true": float((null >= true_score).mean())}

    # ranks of the documented pair among the 49 decoys, per mask
    out["ranks"] = {}
    for kind in ("colour", "blue"):
        rows = sorted([p for p in out["pairs"] if p["mask"] == kind], key=lambda p: -p["score"])
        rank = [i + 1 for i, p in enumerate(rows) if p["verso"] == "33v" and p["recto"] == "40r"][0]
        out["ranks"][kind] = {"rank": rank, "of": len(rows), "top5": [(p["verso"], p["recto"], round(p["score"], 4)) for p in rows[:5]]}

    with open(os.path.join(D, "..", "p1_results.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("ranks:", json.dumps(out["ranks"]))
    print("S1c:", json.dumps(out["s1c"]))


if __name__ == "__main__":
    main()
