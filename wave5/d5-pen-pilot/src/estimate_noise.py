#!/usr/bin/env python3
"""Estimate stroke-level ink-depth noise from the existing Yale scan of f76v.

Purpose: ground the detector power simulation in a real Voynich page instead of
an arbitrary sigma. The Yale JPEG is a compressed, moderate-resolution scan, so
the estimate is an UPPER bound for the 1200 ppi fresh scans of the pilot.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/f76v.jpg")
OUT = Path(__file__).resolve().parent.parent / "data" / "noise_estimate.json"


def main():
    im = np.asarray(Image.open(SHARED).convert("RGB"), dtype=np.float64) / 255.0
    lum = 0.2126 * im[..., 0] + 0.7152 * im[..., 1] + 0.0722 * im[..., 2]
    # local parchment background: median on a 4x downsample, then upsample
    small = lum[::4, ::4]
    bg_small = ndimage.median_filter(small, size=25)
    bg = np.asarray(Image.fromarray(bg_small.astype(np.float32), mode="F")
                    .resize((lum.shape[1], lum.shape[0]), Image.BILINEAR), dtype=np.float64)
    depth = 1.0 - lum / np.maximum(bg, 1e-6)
    ink = depth > 0.25
    # text-like components only: drop the drawing by size/shape
    lab, n = ndimage.label(ink)
    idx = np.arange(1, n + 1)
    areas = ndimage.sum(ink, lab, idx)
    objs = ndimage.find_objects(lab)
    keep = []
    for i, (a, sl) in zip(idx, zip(areas, objs)):
        if sl is None or not (15 <= a <= 4000):
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if h > 80 or w > 300:          # drawing strokes / big blobs
            continue
        keep.append(i)
    keep = np.asarray(keep)
    ones = np.ones_like(depth)
    core = np.asarray(ndimage.median(depth, lab, keep), dtype=np.float64)
    mean = np.asarray(ndimage.mean(depth, lab, keep), dtype=np.float64)
    mean2 = np.asarray(ndimage.mean(depth * depth, lab, keep), dtype=np.float64)
    cnt = np.asarray(ndimage.sum(ones, lab, keep), dtype=np.float64)
    var = np.maximum(mean2 - mean * mean, 0.0)
    within = np.sqrt(var) / np.sqrt(np.maximum(cnt, 1))
    within = within[cnt >= 20]
    # robust spread (MAD -> sigma) of component core depths
    med = float(np.median(core))
    mad = float(np.median(np.abs(core - med)))
    sigma_core = 1.4826 * mad
    res = {
        "source": str(SHARED),
        "components_kept": int(core.size),
        "component_core_depth_median": round(med, 4),
        "component_core_depth_sd_robust": round(sigma_core, 4),
        "component_core_depth_sd_plain": round(float(np.std(core)), 4),
        "median_within_component_se": round(float(np.median(within)), 5),
        "note": "upper bound: Yale JPEG at moderate resolution, compressed; fresh 1200 ppi scans should have lower noise",
    }
    OUT.write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
