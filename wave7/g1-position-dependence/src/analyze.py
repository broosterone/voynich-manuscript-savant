"""G1 position-mediated dependence - main analysis.

For every corpus and line set:
  - word-level MI and CMI given position-class pairs,
  - E1's glyph-boundary S_dep and its CMI given position-class pairs,
  - the reverse MI(position; word class),
with three calibrations:
  - within-line shuffle (bias for MI / S_dep, B8 and E1 convention),
  - position-only surrogate (pre-registered bias model for CMI),
  - within-position-cell permutation of the right word (matched-marginal null
    for CMI; added after the surrogate was found internally inconsistent).
Writes data/results.json and per-cell tables.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from g1lib import (  # noqa: E402
    Corpus, N_POS, POSITIONS, class_ids, cmi, entropy, eva_suffix_class,
    load_lines, mi, suffix2,
)

ROOT = HERE.parent
DATA = ROOT / "data"
SEED = 20261216
B_SHUFFLE = 499
B_SURROGATE = 199
B_CELL = 199


def cell_bounds(C):
    order = np.argsort(C, kind="stable")
    cs = C[order]
    ncell = int(cs.max()) + 1
    bounds = np.searchsorted(cs, np.arange(ncell + 1))
    return order, bounds, ncell


def cell_permute(y, rng, cb):
    order, bounds, ncell = cb
    y2 = y.copy()
    for k in range(ncell):
        lo, hi = bounds[k], bounds[k + 1]
        if hi - lo < 2:
            continue
        seg = order[lo:hi]
        vals = y2[seg].copy()
        rng.shuffle(vals)
        y2[seg] = vals
    return y2


def pair_arrays(corpus, big, min_n, pool):
    gi, P, Q = corpus.pairs(min_n)
    X = pool[big[gi]]
    Y = pool[big[gi + 1]]
    C = P * N_POS + Q
    A = corpus.last_glyph[big[gi]]
    B = corpus.first_glyph[big[gi + 1]]
    return X, Y, C, P, Q, A, B


def reverse_mi(corpus, min_n, cid, rng, n_perm=199):
    m = corpus.slot_mask(min_n)
    pos = corpus.slot_pos[m]
    line = corpus.slot_line[m]
    c = cid[m]
    mi_obs = mi(pos, c)
    h = entropy(c)
    order = np.argsort(line, kind="stable")
    ls = line[order]
    bounds = np.searchsorted(ls, np.arange(int(ls.max()) + 2))
    perm = []
    for _ in range(n_perm):
        p = pos.copy()
        for k in range(len(bounds) - 1):
            lo, hi = bounds[k], bounds[k + 1]
            if hi - lo < 2:
                continue
            seg = order[lo:hi]
            vals = p[seg].copy()
            rng.shuffle(vals)
            p[seg] = vals
        perm.append(mi(p, c))
    perm = np.array(perm)
    return {"n": int(m.sum()), "n_classes": int(len(np.unique(c))), "mi": mi_obs,
            "h_class": h, "nmi": (mi_obs / h if h else None),
            "mi_perm_mean": float(perm.mean()),
            "delta": mi_obs - float(perm.mean()),
            "p": float((1 + (perm >= mi_obs).sum()) / (n_perm + 1))}


def cell_table(corpus, big, min_n, pool):
    X, Y, C, *_ = pair_arrays(corpus, big, min_n, pool)
    out = []
    for k in np.unique(C):
        s = C == k
        out.append({"pos_i": POSITIONS[int(k) // N_POS],
                    "pos_j": POSITIONS[int(k) % N_POS],
                    "n": int(s.sum()), "mi": mi(X[s], Y[s]),
                    "weighted": float(s.sum() / len(C) * mi(X[s], Y[s]))})
    return out


def run(corpus, min_n, n_shuffle=B_SHUFFLE, n_surrogate=B_SURROGATE, n_cell=B_CELL,
        vocab_min=5, seed=SEED, reverse=False, cells=False, eva=False,
        fine_position=False):
    rng = np.random.default_rng(seed)
    pool = corpus.pool_table(vocab_min)
    X, Y, C, P, Q, A, B = pair_arrays(corpus, corpus.concat, min_n, pool)
    mi_obs, cmi_obs = mi(X, Y), cmi(X, Y, C)
    dep_obs, cmi_dep_obs = mi(A, B), cmi(A, B, C)
    cb = cell_bounds(C)

    mi_sh, dep_sh = [], []
    for _ in range(n_shuffle):
        big = corpus.shuffle(rng)
        Xs, Ys, _, _, _, As, Bs = pair_arrays(corpus, big, min_n, pool)
        mi_sh.append(mi(Xs, Ys))
        dep_sh.append(mi(As, Bs))

    mi_su, cmi_su, dep_su, cmi_dep_su = [], [], [], []
    for _ in range(n_surrogate):
        big = corpus.surrogate(rng, min_n)
        Xs, Ys, Cs, _, _, As, Bs = pair_arrays(corpus, big, min_n, pool)
        mi_su.append(mi(Xs, Ys))
        cmi_su.append(cmi(Xs, Ys, Cs))
        dep_su.append(mi(As, Bs))
        cmi_dep_su.append(cmi(As, Bs, Cs))

    cmi_cp, cmi_dep_cp = [], []
    for _ in range(n_cell):
        cmi_cp.append(cmi(X, cell_permute(Y, rng, cb), C))
        cmi_dep_cp.append(cmi(A, cell_permute(B, rng, cb), C))

    mi_sh, dep_sh = np.array(mi_sh), np.array(dep_sh)
    mi_su, cmi_su = np.array(mi_su), np.array(cmi_su)
    dep_su, cmi_dep_su = np.array(dep_su), np.array(cmi_dep_su)
    cmi_cp, cmi_dep_cp = np.array(cmi_cp), np.array(cmi_dep_cp)

    w = {"mi_obs": mi_obs, "mi_shuf_mean": float(mi_sh.mean()),
         "delta_mi": mi_obs - float(mi_sh.mean()),
         "mi_surr_mean": float(mi_su.mean()),
         "mi_pos_surr": float(mi_su.mean() - mi_sh.mean()),
         "cmi_obs": cmi_obs, "cmi_surr_mean": float(cmi_su.mean()),
         "delta_cmi_surr": cmi_obs - float(cmi_su.mean()),
         "p_pos_surr": float((1 + (cmi_su >= cmi_obs).sum()) / (n_surrogate + 1)),
         "cmi_cell_mean": float(cmi_cp.mean()),
         "delta_cmi_cell": cmi_obs - float(cmi_cp.mean()),
         "p_cell": float((1 + (cmi_cp >= cmi_obs).sum()) / (n_cell + 1)),
         "cell_p99": float(np.percentile(cmi_cp, 99)),
         "cmi_given_p": cmi(X, Y, P), "cmi_given_q": cmi(X, Y, Q)}
    w["share_surr"] = (w["delta_cmi_surr"] / w["delta_mi"]) if w["delta_mi"] > 0.01 else None
    w["share_cell"] = (w["delta_cmi_cell"] / w["delta_mi"]) if w["delta_mi"] > 0.01 else None

    g = {"dep_obs": dep_obs, "dep_shuf_mean": float(dep_sh.mean()),
         "delta_dep": dep_obs - float(dep_sh.mean()),
         "dep_surr_mean": float(dep_su.mean()),
         "cmi_obs": cmi_dep_obs, "cmi_surr_mean": float(cmi_dep_su.mean()),
         "delta_cmi_surr": cmi_dep_obs - float(cmi_dep_su.mean()),
         "p_pos_surr": float((1 + (cmi_dep_su >= cmi_dep_obs).sum()) / (n_surrogate + 1)),
         "cmi_cell_mean": float(cmi_dep_cp.mean()),
         "delta_cmi_cell": cmi_dep_obs - float(cmi_dep_cp.mean()),
         "p_cell": float((1 + (cmi_dep_cp >= cmi_dep_obs).sum()) / (n_cell + 1)),
         "cell_p99": float(np.percentile(cmi_dep_cp, 99))}
    g["share_surr"] = (g["delta_cmi_surr"] / g["delta_dep"]) if g["delta_dep"] > 0.01 else None
    g["share_cell"] = (g["delta_cmi_cell"] / g["delta_dep"]) if g["delta_dep"] > 0.01 else None

    res = {"min_n": min_n, "vocab_min": vocab_min,
           "n_pairs": int(len(X)),
           "vocab_size": int(len(np.unique(pool)) - (1 if (pool == 0).any() else 0)),
           "n_shuffle": n_shuffle, "n_surrogate": n_surrogate, "n_cell": n_cell,
           "word": w, "glyph": g}
    if fine_position:
        gi, _, _ = corpus.pairs(min_n)
        line = corpus.pair_line[corpus.pair_mask(min_n)]
        i = gi - corpus.offsets[line]
        right = corpus.lengths[line] - 1 - i
        Cf = np.minimum(i, 8) * 9 + np.minimum(right, 8)
        cbf = cell_bounds(Cf)
        cmi_f = cmi(X, Y, Cf)
        cp = np.array([cmi(X, cell_permute(Y, rng, cbf), Cf) for _ in range(n_cell)])
        res["fine_position"] = {
            "n_cells": int(len(np.unique(Cf))), "cmi_obs": cmi_f,
            "cmi_cell_mean": float(cp.mean()),
            "delta_cmi_cell": cmi_f - float(cp.mean()),
            "p_cell": float((1 + (cp >= cmi_f).sum()) / (n_cell + 1)),
        }
    if reverse:
        words = corpus.concat[corpus.slot_gi]
        res["reverse"] = {
            "suffix2": reverse_mi(corpus, min_n,
                                  class_ids([suffix2(corpus.vocab[i]) for i in words]),
                                  np.random.default_rng(seed + 1)),
            "word": reverse_mi(corpus, min_n, pool[words], np.random.default_rng(seed + 2)),
        }
        if eva:
            res["reverse"]["eva_suffix"] = reverse_mi(
                corpus, min_n,
                class_ids([eva_suffix_class(corpus.vocab[i]) for i in words]),
                np.random.default_rng(seed + 3))
    if cells:
        res["cells"] = cell_table(corpus, corpus.concat, min_n, pool)
    return res


def rewrap(tokens, lengths):
    lines, k, j = [], 0, 0
    while k < len(tokens):
        n = int(lengths[j % len(lengths)])
        lines.append(tokens[k:k + n])
        k += n
        j += 1
    return lines


def main():
    t0 = time.time()
    out = {}
    files = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt",
             "LATIN": "latin_pg218.txt", "NAIBBE": "naibbe_ciphertext.txt",
             "TIMM": "timm_selfcitation.txt"}
    corpora = {}
    for name in files:
        corpora[name] = Corpus(load_lines(DATA / files[name], name), name)
        print(name, "loaded", len(corpora[name].vocab), "types", flush=True)
    out["ZL_lengths"] = corpora["ZL"].lengths.tolist()
    for name, c in corpora.items():
        out[name + "/n5"] = run(c, 5, reverse=(name in ("ZL", "IT", "LATIN")),
                               cells=(name in ("ZL", "IT", "LATIN")),
                               eva=(name == "ZL"), fine_position=(name in ("ZL", "IT", "LATIN")))
        print(name + "/n5", round(time.time() - t0, 1), "s", flush=True)
        if name in ("ZL", "IT", "LATIN"):
            out[name + "/n2"] = run(c, 2, n_shuffle=99, n_surrogate=99, n_cell=99)
            print(name + "/n2", round(time.time() - t0, 1), "s", flush=True)
            for k in (2, 20, 1000000):
                out[f"{name}/n5_v{k}"] = run(c, 5, n_shuffle=99, n_surrogate=99,
                                            n_cell=99, vocab_min=k)
                print(f"{name}/v{k}", round(time.time() - t0, 1), "s", flush=True)
    lat = corpora["LATIN"]
    toks = [lat.vocab[i] for i in lat.concat if i >= 0]
    lat_wrap = Corpus(rewrap(toks, corpora["ZL"].lengths), "LATIN_rewrap")
    out["LATIN_rewrap/n5"] = run(lat_wrap, 5, reverse=True, fine_position=True)
    print("LATIN_rewrap", round(time.time() - t0, 1), "s", flush=True)
    with open(DATA / "results.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("written", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
