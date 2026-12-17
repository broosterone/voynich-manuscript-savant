#!/usr/bin/env python3
"""Registration control for quire-mark detail crops.

Implements the method described in study 148 (alxbouchard/voynich-research,
research/2026-12-15-reclames/METHODS.md): high-pass shade, then a similarity
transform estimated on a fit window and evaluated unchanged on a check window.

Linear part (origin at fit-patch centre): rows (1+k, -t) and (t, 1+k).
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import minimize


def load_gray(path):
    return np.asarray(Image.open(path).convert('L'), dtype=np.float64)


def highpass(a, r_big=10.0, r_small=1.0):
    return np.clip(ndi.gaussian_filter(a, r_big) - ndi.gaussian_filter(a, r_small), 0, None)


def sample(img, xs, ys):
    """Bilinear sample img at float coordinates (xs, ys)."""
    return ndi.map_coordinates(img, [ys, xs], order=1, mode='nearest')


def patch_coords(box, centre):
    x0, y0, x1, y1 = box
    ys, xs = np.mgrid[y0:y1, x0:x1]
    return xs.astype(float) - centre[0], ys.astype(float) - centre[1]


def transform(x, y, params, centre=(0.0, 0.0)):
    """Map source offsets (from centre) into target coordinates.

    dx, dy translate the source patch centre in the target image; the linear
    part is the similarity rows (1+k, -t), (t, 1+k).
    """
    dx, dy, k, t = params
    return (centre[0] + dx + (1 + k) * x - t * y,
            centre[1] + dy + t * x + (1 + k) * y)


def corr(src_vals, tgt_vals):
    s = src_vals - src_vals.mean()
    t = tgt_vals - tgt_vals.mean()
    den = np.sqrt((s * s).sum() * (t * t).sum())
    return float((s * t).sum() / den) if den > 0 else 0.0


def eval_box(src_hp, tgt_hp, box, centre, params):
    x, y = patch_coords(box, centre)
    tx, ty = transform(x, y, params, centre)
    vals = sample(tgt_hp, tx, ty)
    return corr(src_hp[box[1]:box[3], box[0]:box[2]].ravel(), vals.ravel())


def fit_registration(src_hp, tgt_hp, fit_box, init=(0, 0, 0, 0)):
    centre = ((fit_box[0] + fit_box[2]) / 2.0, (fit_box[1] + fit_box[3]) / 2.0)

    def neg(p):
        return -eval_box(src_hp, tgt_hp, fit_box, centre, p)

    best = None
    # multi-start around plausible small transforms
    for dx0 in (init[0] - 6, init[0], init[0] + 6):
        for dy0 in (init[1] - 6, init[1], init[1] + 6):
            for k0 in (-0.06, 0.0, 0.06):
                for t0 in (-0.06, 0.0, 0.06):
                    r = minimize(neg, [dx0, dy0, k0, t0], method='Nelder-Mead',
                                 options={'maxiter': 2000, 'xatol': 1e-4, 'fatol': 1e-8})
                    if best is None or r.fun < best.fun:
                        best = r
    return best.x


def report_pair(name, src_path, tgt_path, fit_box, check_box, init=(0, 0, 0, 0)):
    src_hp = highpass(load_gray(src_path))
    tgt_hp = highpass(load_gray(tgt_path))
    centre = ((fit_box[0] + fit_box[2]) / 2.0, (fit_box[1] + fit_box[3]) / 2.0)
    p = fit_registration(src_hp, tgt_hp, fit_box, init)
    left = eval_box(src_hp, tgt_hp, fit_box, centre, p)
    right = eval_box(src_hp, tgt_hp, check_box, centre, p)
    shifts = {}
    for tag, d in (('xminus', (-40, 0)), ('xplus', (40, 0)), ('yminus', (0, -40)), ('yplus', (0, 40))):
        shifts[tag] = eval_box(src_hp, tgt_hp, check_box, centre, (p[0] + d[0], p[1] + d[1], p[2], p[3]))
    return dict(name=name, dx=p[0], dy=p[1], k=p[2], t=p[3],
                left=left, right=right, shifts=shifts)


if __name__ == '__main__':
    import json, sys
    data = sys.argv[1] if len(sys.argv) > 1 else 'data'
    pairs = [
        ('d06_to_d05_control', f'{data}/d06_f17v_1006107_2317_3479_368_234.jpg',
         f'{data}/d05_f16v_1006105_2330_3495_370_235.jpg',
         (124, 95, 180, 148), (180, 94, 246, 180)),
    ]
    out = []
    for name, s, t, fb, cb in pairs:
        res = report_pair(name, s, t, fb, cb, init=(9, 3, 0, 0))
        out.append(res)
        print(json.dumps(res, indent=1))
