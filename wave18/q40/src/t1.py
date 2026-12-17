"""T1 - trace on the lines: 8-window coverage test (Q40, pre-registered).

For a candidate mark m and every window of 8 consecutive whole groups:
  covered iff some group in the window ends with m (LTR) or starts with m
  (RTL), or the position is FREE (primary treatment).
E(m) = minimum number of extra mark positions needed to cover all windows
(exact: uncovered window starts form runs, a point covers 8 consecutive
starts, so a run of length L costs ceil(L/8)).
"""
import numpy as np

FREE = -1


def _glyphs(token):
    from corpus import glyphs
    return glyphs(token)


def encode_segments(segments, vocab):
    """Return list of dicts with int arrays of first/last glyphs per token."""
    out = []
    for s in segments:
        first, last = [], []
        for tok in s["tokens"]:
            if tok is None:
                first.append(FREE)
                last.append(FREE)
            else:
                g = [vocab.setdefault(x, len(vocab)) for x in _glyphs(tok)]
                first.append(g[0])
                last.append(g[-1])
        out.append({"page": s["page"], "hand": s["hand"],
                    "lang": s.get("lang", "?"),
                    "first": np.array(first, dtype=np.int32),
                    "last": np.array(last, dtype=np.int32),
                    "rows": [tuple(r) for r in s["rows"]]})
    return out


def _min_points(uncovered):
    if not uncovered.any():
        return 0
    d = np.diff(np.concatenate(([0], uncovered.astype(np.int8), [0])))
    st = np.where(d == 1)[0]
    en = np.where(d == -1)[0]
    return int(np.sum(np.ceil((en - st) / 8.0)))


def _window_stats(occ, free, free_cover=True):
    """Windows of 8 over one row/segment. Returns (total, covered, E)."""
    n = len(occ)
    if n < 8:
        return 0, 0, 0
    w = n - 7
    if free_cover:
        valid = np.ones(w, dtype=bool)
    else:
        valid = np.convolve(free.astype(np.int8), np.ones(8, dtype=np.int8),
                            mode="valid") == 0
    o = (occ | free) if free_cover else occ
    cs = np.concatenate(([0], np.cumsum(o.astype(np.int64))))
    has = ((cs[8:] - cs[:-8]) > 0) & valid
    return int(valid.sum()), int(has.sum()), _min_points(valid & ~has)


def t1_scan(encoded, direction="ltr", mode="T1a", free_cover=True):
    """Return dict sign_id -> {freq, windows, covered, E, cov}."""
    key = "last" if direction == "ltr" else "first"
    cand = set()
    for seg in encoded:
        arr = seg[key]
        cand.update(int(x) for x in arr if x != FREE)
    res = {c: {"freq": 0, "windows": 0, "covered": 0, "E": 0} for c in cand}
    for seg in encoded:
        arr = seg[key]
        free = arr == FREE
        for c in cand:
            res[c]["freq"] += int(np.sum(arr == c))
        if mode == "T1a":
            pieces = [(arr, free)]
        else:
            pieces = [(arr[a:b], free[a:b]) for a, b in seg["rows"]]
        for piece, pf in pieces:
            if len(piece) < 8:
                continue
            present = set(int(x) for x in piece if x != FREE)
            base = _window_stats(np.zeros(len(piece), dtype=bool), pf,
                                 free_cover)
            for c in cand:
                if c in present:
                    total, covered, e = _window_stats(piece == c, pf,
                                                      free_cover)
                else:
                    total, covered, e = base
                r = res[c]
                r["windows"] += total
                r["covered"] += covered
                r["E"] += e
    for c in res:
        r = res[c]
        r["cov"] = r["covered"] / r["windows"] if r["windows"] else 0.0
    return res


def best_sign(res):
    return min(res, key=lambda c: (res[c]["E"], -res[c]["cov"], -res[c]["freq"]))


def flatten(encoded, key):
    """Concatenate the chosen glyph arrays and mark valid 8-window starts."""
    parts = [s[key] for s in encoded]
    bounds = np.cumsum([0] + [len(p) for p in parts]).astype(int)
    flat = (np.concatenate(parts) if parts else np.array([], dtype=np.int32))
    valid = np.zeros(max(len(flat) - 7, 0), dtype=bool)
    for a, b in zip(bounds[:-1], bounds[1:]):
        if b - a >= 8:
            valid[a:b - 7] = True
    return flat, bounds, valid


def t1_scan_fast(encoded, direction="ltr", free_cover=True, signs=None):
    """Vectorised T1a scan (same statistic as t1_scan). signs: optional subset."""
    key = "last" if direction == "ltr" else "first"
    flat, bounds, valid = flatten(encoded, key)
    if len(flat) < 8:
        return {}
    free = flat == FREE
    cand = set(int(x) for x in flat if x != FREE)
    if signs is not None:
        cand &= set(signs)
    tot = int(valid.sum())
    res = {}
    for c in cand:
        o = (flat == c) | free if free_cover else (flat == c)
        cs = np.concatenate(([0], np.cumsum(o, dtype=np.int64)))
        has = (cs[8:] - cs[:-8]) > 0
        has &= valid
        cov = int(has.sum())
        unc = valid & ~has
        d = np.diff(np.concatenate(([0], unc.astype(np.int8), [0])))
        st = np.where(d == 1)[0]
        en = np.where(d == -1)[0]
        E = int(np.sum(np.ceil((en - st) / 8.0))) if len(st) else 0
        res[c] = {"freq": int((flat == c).sum()), "windows": tot,
                  "covered": cov, "E": E,
                  "cov": cov / tot if tot else 0.0}
    return res
