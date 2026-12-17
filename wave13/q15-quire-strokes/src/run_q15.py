#!/usr/bin/env python3
"""Run the pre-registered Q15 geometric control on the quire-mark pairs."""
import csv
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import minimize
from scipy.signal import fftconvolve

from registration import highpass, load_gray, sample, corr, patch_coords

DATA = 'data'
PAIRS = {
    'q1': ('data/d02_f7v_1006089_2092_3560_299_136.jpg',
           'data/d03_f8v_1006091_2097_3397_381_301.jpg'),
    'q3': ('data/d07_f23v_1006119_2407_3508_251_185.jpg',
           'data/d08_f24v_1006121_2396_3402_332_293.jpg'),
}
CONTROL = ('data/d06_f17v_1006107_2317_3479_368_234.jpg',
           'data/d05_f16v_1006105_2330_3495_370_235.jpg')
NEGATIVE = ('data/d02_f7v_1006089_2092_3560_299_136.jpg',
            'data/d05_f16v_1006105_2330_3495_370_235.jpg')


def otsu(a):
    hist, _ = np.histogram(a, bins=256, range=(0, 255))
    hist = hist / hist.sum()
    omega = np.cumsum(hist)
    mu = np.cumsum(hist * np.arange(256))
    mu_t = mu[-1]
    sigma = (mu_t * omega - mu) ** 2 / (omega * (1 - omega) + 1e-12)
    return int(np.argmax(sigma))


def border_touching(lab_slice, shape, margin=0):
    y0, y1 = lab_slice[0].start, lab_slice[0].stop
    x0, x1 = lab_slice[1].start, lab_slice[1].stop
    return (y0 <= margin or x0 <= margin
            or y1 >= shape[0] - margin or x1 >= shape[1] - margin)


def components(a, mask):
    lab, n = ndi.label(mask, structure=np.ones((3, 3)))
    objs = ndi.find_objects(lab)
    out = []
    for i, sl in enumerate(objs, 1):
        if sl is None:
            continue
        m = lab[sl] == i
        out.append(dict(area=int(m.sum()), box=(sl[1].start, sl[0].start,
                                               sl[1].stop, sl[0].stop)))
    return out


def select_windows(path, rule='primary'):
    """Pre-registered mechanical rule (Otsu, then percentile fallback).

    rule='percentile' is a documented secondary analysis using the fixed
    percentile threshold directly (chosen before correlations by the
    descriptive inventory of the strokes).
    """
    a = load_gray(path)
    modes = ('otsu', 'percentile') if rule == 'primary' else ('percentile',)
    for mode in modes:
        if mode == 'otsu':
            thr = otsu(a)
            mask = a < thr
        else:
            bg = np.percentile(a, 90)
            dark = bg - a
            thr = max(30.0, float(np.percentile(dark, 99.0)))
            mask = dark > thr
        comps = [c for c in components(a, mask)
                 if c['area'] >= 20 and not border_touching(
                     (slice(c['box'][1], c['box'][3]), slice(c['box'][0], c['box'][2])),
                     a.shape)]
        comps.sort(key=lambda c: -c['area'])
        if len(comps) >= 2:
            pad = 6
            fb = tuple([max(0, comps[0]['box'][0] - pad), max(0, comps[0]['box'][1] - pad),
                        comps[0]['box'][2] + pad, comps[0]['box'][3] + pad])
            cb = tuple([max(0, comps[1]['box'][0] - pad), max(0, comps[1]['box'][1] - pad),
                        comps[1]['box'][2] + pad, comps[1]['box'][3] + pad])
            cb = largest_disjoint(cb, fb)
            if cb is None:
                continue
            return fb, cb, mode, thr, [c['area'] for c in comps[:3]]
    return None, None, mode, thr, [c['area'] for c in comps[:3]]


def largest_disjoint(box, other):
    """Largest sub-box of box that does not overlap other."""
    x0, y0, x1, y1 = box
    ox0, oy0, ox1, oy1 = other
    if x1 <= ox0 or x0 >= ox1 or y1 <= oy0 or y0 >= oy1:
        return box
    cands = []
    if ox0 > x0:
        cands.append((x0, y0, min(x1, ox0), y1))
    if ox1 < x1:
        cands.append((max(x0, ox1), y0, x1, y1))
    if oy0 > y0:
        cands.append((x0, y0, x1, min(y1, oy0)))
    if oy1 < y1:
        cands.append((x0, max(y0, oy1), x1, y1))
    cands = [c for c in cands if c[2] - c[0] >= 8 and c[3] - c[1] >= 8]
    if not cands:
        return None
    return max(cands, key=lambda c: (c[2] - c[0]) * (c[3] - c[1]))


def ncc_map(I, T):
    T = T - T.mean()
    n = T.size
    num = fftconvolve(I, T[::-1, ::-1], mode='valid')
    ones = np.ones(T.shape)
    s1 = fftconvolve(I, ones, mode='valid')
    s2 = fftconvolve(I * I, ones, mode='valid')
    den = np.sqrt((s2 - s1 * s1 / n) * (T * T).sum())
    return num / np.maximum(den, 1e-9)


def top_peaks(m, n=6, min_dist=12):
    peaks = []
    work = m.copy()
    for _ in range(n):
        y, x = np.unravel_index(np.argmax(work), work.shape)
        peaks.append((float(work[y, x]), int(x), int(y)))
        y0, y1 = max(0, y - min_dist), min(work.shape[0], y + min_dist + 1)
        x0, x1 = max(0, x - min_dist), min(work.shape[1], x + min_dist + 1)
        work[y0:y1, x0:x1] = -np.inf
    return peaks


def eval_box(src_hp, tgt_hp, box, centre, params):
    x, y = patch_coords(box, centre)
    tx = centre[0] + params[0] + (1 + params[2]) * x - params[3] * y
    ty = centre[1] + params[1] + params[3] * x + (1 + params[2]) * y
    vals = sample(tgt_hp, tx, ty)
    return corr(src_hp[box[1]:box[3], box[0]:box[2]].ravel(), vals.ravel())


def register(src_path, tgt_path, fit_box, check_box, scales=(0.9, 0.95, 1.0, 1.05, 1.1)):
    src_hp = highpass(load_gray(src_path))
    tgt_hp = highpass(load_gray(tgt_path))
    centre = ((fit_box[0] + fit_box[2]) / 2.0, (fit_box[1] + fit_box[3]) / 2.0)
    T0 = src_hp[fit_box[1]:fit_box[3], fit_box[0]:fit_box[2]]
    starts = []
    for s in scales:
        timg = np.asarray(Image.fromarray(T0).resize(
            (max(8, int(round(T0.shape[1] * s))), max(8, int(round(T0.shape[0] * s)))),
            Image.BILINEAR), dtype=np.float64)
        m = ncc_map(tgt_hp, timg)
        for val, x, y in top_peaks(m, n=3):
            dx = x + timg.shape[1] / 2.0 - centre[0]
            dy = y + timg.shape[0] / 2.0 - centre[1]
            starts.append((val, dx, dy, s - 1.0))

    def neg(p):
        return -eval_box(src_hp, tgt_hp, fit_box, centre, p)

    best = None
    for _, dx, dy, k in starts:
        r = minimize(neg, [dx, dy, k, 0.0], method='Nelder-Mead',
                     options={'maxiter': 3000, 'xatol': 1e-4, 'fatol': 1e-9})
        if best is None or r.fun < best.fun:
            best = r
    p = best.x
    left = eval_box(src_hp, tgt_hp, fit_box, centre, p)
    right = eval_box(src_hp, tgt_hp, check_box, centre, p)
    shifts = {}
    for tag, d in (('xminus', (-40, 0)), ('xplus', (40, 0)),
                   ('yminus', (0, -40)), ('yplus', (0, 40))):
        shifts[tag] = eval_box(src_hp, tgt_hp, check_box, centre,
                               (p[0] + d[0], p[1] + d[1], p[2], p[3]))
    return dict(dx=float(p[0]), dy=float(p[1]), k=float(p[2]), t=float(p[3]),
                fit=float(left), check=float(right), shifts=shifts)


def main():
    rule = sys.argv[1] if len(sys.argv) > 1 else 'primary'
    rows = []
    # C1: positive control with published boxes
    res = register(*CONTROL, fit_box=(124, 95, 180, 148), check_box=(180, 94, 246, 180))
    res['id'] = 'C1_d06_d05'
    res['fit_box'], res['check_box'] = '124,95,180,148', '180,94,246,180'
    res['window_mode'] = 'published'
    rows.append(res)
    print('C1', json.dumps(res), flush=True)
    # Q15 pairs and C2 negative
    for pid, (s, t) in list(PAIRS.items()) + [('C2_d02_d05', NEGATIVE)]:
        fb, cb, mode, thr, areas = select_windows(s, rule)
        if fb is None:
            rows.append(dict(id=pid, window_mode=mode, error='underdetermined'))
            print(pid, 'underdetermined', flush=True)
            continue
        res = register(s, t, fb, cb)
        res.update(id=pid, fit_box=','.join(map(str, fb)),
                   check_box=','.join(map(str, cb)), window_mode=mode)
        rows.append(res)
        print(pid, json.dumps(res), flush=True)
    keys = ['id', 'window_mode', 'fit_box', 'check_box', 'dx', 'dy', 'k', 't', 'fit', 'check',
            'shifts', 'error']
    suffix = '' if rule == 'primary' else '_percentile'
    with open(f'{DATA}/registration_q15{suffix}.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            r = dict(r)
            if 'shifts' in r:
                r['shifts'] = json.dumps(r['shifts'], sort_keys=True)
            w.writerow(r)


if __name__ == '__main__':
    main()
