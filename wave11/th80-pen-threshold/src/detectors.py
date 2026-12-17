"""TH80 detectors, fixed by PRE-REGISTRATION.md. No thresholds are chosen here."""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent.parent
PROFILE = BASE / "data/161/resultats/calibrage.tsv"

NAMES = ("D0_R161", "D1_J", "D2_DER", "D3_MF6", "D4_CUSUM", "D5_POOL")
CUTS = np.arange(6, 30)          # same candidate set as rank.jumps on 32 values


def load_profile(path=PROFILE):
    rows = list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))
    kept = [r for r in rows if r["keep"] == "1"]
    parts = defaultdict(list)
    for r in kept:
        parts[r["part"]].append((int(r["row"]), float(r["depth"])))
    return {p: v for p, v in parts.items()}


def med3(x):
    """x: (N, T). Returns (N, T-2) medians of 3 consecutive values (exact, fast)."""
    out = []
    for t in range(x.shape[1]-2):
        a, b, c = x[:, t], x[:, t+1], x[:, t+2]
        out.append(np.maximum(np.minimum(a, b), np.minimum(np.maximum(a, b), c)))
    return np.stack(out, axis=1)


def mean3(x):
    return np.mean(np.stack([x[:, t:t+3] for t in range(x.shape[1]-2)], axis=1), axis=2)


def row_stats(parts):
    """Row mean and SD of the D1 score on the CLEAN profile, per (part, row)."""
    stats = {}
    all_scores = []
    for p, seq in parts.items():
        depths = np.array([d for _, d in seq])
        m = med3(depths[None, :])[0]
        rows = np.array([r for r, _ in seq])
        per_row = defaultdict(list)
        for i in CUTS:
            if i + 3 > len(depths):
                continue
            r = rows[i]
            if rows[i-6] == r and rows[i+2] == r:
                per_row[r].append(m[i] - m[i-3])
        for r, v in per_row.items():
            stats[(p, r)] = (float(np.mean(v)), float(np.std(v)), len(v))
            all_scores += v
    pooled = (float(np.mean(all_scores)), float(np.std(all_scores)))
    return {k: (mu, sd if (n >= 10 and sd > 0) else pooled[1])
            for k, (mu, sd, n) in stats.items()}, pooled


def placements(parts):
    """All (part, origin, cut) placements and their 32-value clean blocks."""
    out = []
    for p, seq in parts.items():
        depths = np.array([d for _, d in seq])
        rows = np.array([r for r, _ in seq])
        for start in range(0, len(depths) - 31, 4):
            block = depths[start:start+32]
            for cut in range(8, 25):
                out.append(dict(part=p, origin=start, cut=cut, block=block,
                                rows=rows[start:start+32]))
    return out


def inject(block, cut, amplitude):
    data = block.copy()
    for j in range(1, 9):
        data[cut-9+j] = round(float(block[cut-9+j]) * (1 - amplitude*j/8), 6)
    return data


def scores(x, stats, pooled):
    """x: (N, 32) blocks. Returns dict name -> (N, 30) scores at CUTS."""
    m = med3(x); u = mean3(x)
    c = m[:, CUTS]; b = m[:, CUTS-3]; a = m[:, CUTS-6]
    out = {}
    out["D0_R161"] = c - b - np.maximum(0.0, 0.04 - (a - b))
    out["D1_J"] = c - b
    out["D2_DER"] = u[:, CUTS] - u[:, CUTS-3]
    w = np.arange(1, 7) / 6
    num = np.zeros((x.shape[0], len(CUTS)))
    for j in range(1, 7):
        num += w[j-1] * (u[:, CUTS] - x[:, CUTS-6+j-1])
    out["D3_MF6"] = num / np.sum(w**2)
    s = np.zeros((x.shape[0], 32))
    mm = np.median(x, axis=1, keepdims=True)
    for t in range(32):
        s[:, t] = np.maximum(0.0, (s[:, t-1] if t else 0.0) + mm[:, 0] - x[:, t])
    out["D4_CUSUM"] = s[:, CUTS-1]
    # D5 needs per-placement rows, handled by the caller
    out["D5_POOL"] = None
    return out


def d5_pool(x, rows, stats, pooled):
    m = med3(x)
    j = m[:, CUTS] - m[:, CUTS-3]
    z = np.empty_like(j)
    for n in range(x.shape[0]):
        for k, i in enumerate(CUTS):
            r = rows[n, i]
            mu, sd = stats.get((None, r), pooled)
            z[n, k] = (j[n, k] - mu) / sd
    return z


def d5_mats(rows, part, stats, pooled):
    """Per-(placement, cut) row mean/SD matrices for D5, computed once."""
    mu = np.empty((rows.shape[0], len(CUTS)))
    sd = np.empty((rows.shape[0], len(CUTS)))
    for n in range(rows.shape[0]):
        for k, i in enumerate(CUTS):
            m, s = stats.get((part[n], rows[n, i]), pooled)
            mu[n, k], sd[n, k] = m, s
    return mu, sd


def d5_z(x, mu, sd):
    m = med3(x)
    j = m[:, CUTS] - m[:, CUTS-3]
    return (j - mu) / sd
