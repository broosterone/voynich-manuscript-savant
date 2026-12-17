#!/usr/bin/env python3
'''Pixel traits per page on the 119 herbal pages (900 px Yale derivatives).

- bleu/vert/rouge : exact same detector as the Codex study (couleurs.py).
- dessin_peint   : painted-area share, S > 0.30 and V > 0.40 (calibrated on 4 pages, no text used).
- dessin_bbox    : robust bounding-box area share of paint pixels (2-98 % coordinate quantiles).
'''
import json, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, 'data', 'img900')

def traits(chemin):
    im = Image.open(chemin).convert('RGB')
    w, h = im.size
    im = im.crop((int(w * 0.08), int(h * 0.05), int(w * 0.92), int(h * 0.95)))
    a = np.asarray(im.convert('HSV'), dtype=np.float32)
    H = a[..., 0] * 360 / 255; S = a[..., 1] / 255; V = a[..., 2] / 255
    page = V > 0.35
    n = page.sum()
    bleu = page & (H > 185) & (H < 265) & (S > 0.22) & (V > 0.25)
    vert = page & (H > 70) & (H < 175) & (S > 0.25)
    rouge = page & ((H < 16) | (H > 340)) & (S > 0.50) & (V > 0.30)
    peint = (S > 0.30) & (V > 0.40)
    ys, xs = np.nonzero(peint)
    if len(xs) > 50:
        x0, x1 = np.percentile(xs, [2, 98]); y0, y1 = np.percentile(ys, [2, 98])
        bbox = float((x1 - x0) * (y1 - y0) / (im.size[0] * im.size[1]))
    else:
        bbox = 0.0
    return dict(bleu=float(bleu.sum() / n), vert=float(vert.sum() / n), rouge=float(rouge.sum() / n),
                dessin_peint=float(peint.mean()), dessin_bbox=bbox)

if __name__ == '__main__':
    out = {}
    for f in sorted(os.listdir(IMG)):
        if f.endswith('.jpg'):
            out[f[:-4]] = traits(os.path.join(IMG, f))
    json.dump(out, open(os.path.join(ROOT, 'data', 'traits.json'), 'w'), indent=1)
    print(len(out), 'pages measured')