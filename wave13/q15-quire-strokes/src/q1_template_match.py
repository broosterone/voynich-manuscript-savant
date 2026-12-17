#!/usr/bin/env python3
"""Exploratory single-feature match for quire mark 1 (no transform validation possible)."""
import numpy as np
from PIL import Image
from scipy.signal import fftconvolve

from registration import highpass, load_gray


def ncc_map(I, T):
    T = T - T.mean()
    n = T.size
    num = fftconvolve(I, T[::-1, ::-1], mode='valid')
    ones = np.ones(T.shape)
    s1 = fftconvolve(I, ones, mode='valid')
    s2 = fftconvolve(I * I, ones, mode='valid')
    den = np.sqrt(np.maximum((s2 - s1 * s1 / n) * (T * T).sum(), 0))
    return num / np.maximum(den, 1e-9)


def match(src_path, box, tgt_path, scales=np.arange(0.8, 1.21, 0.05)):
    S = highpass(load_gray(src_path))
    M = highpass(load_gray(tgt_path))
    T0 = S[box[1]:box[3], box[0]:box[2]]
    out = []
    for s in scales:
        T = np.asarray(Image.fromarray(T0).resize(
            (max(6, round(T0.shape[1] * s)), max(6, round(T0.shape[0] * s))),
            Image.BILINEAR), dtype=np.float64)
        m = ncc_map(M, T)
        y, x = np.unravel_index(np.argmax(m), m.shape)
        out.append((float(m[y, x]), float(s), int(x), int(y),
                    int(x + T.shape[1] / 2), int(y + T.shape[0] / 2)))
    out.sort(reverse=True)
    return out


if __name__ == '__main__':
    d02 = 'data/d02_f7v_1006089_2092_3560_299_136.jpg'
    d03 = 'data/d03_f8v_1006091_2097_3397_381_301.jpg'
    for name, box in [('upper stroke', (120, 63, 144, 111)),
                      ('lower blob', (122, 117, 159, 142))]:
        res = match(d02, box, d03)
        print(name, 'box', box)
        for r in res[:5]:
            print('   ncc=%.3f scale=%.2f topleft=(%d,%d) centre=(%d,%d)' % r)
