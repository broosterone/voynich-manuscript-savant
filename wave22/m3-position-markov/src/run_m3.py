#!/usr/bin/env python3
"""M3 position Markov: runner.

Pre-registration: ../PRE-REGISTRATION.md.
Usage: python3 run_m3.py <ZL|IT|LATIN|ZL_full|bench>
Writes ../data/results_<tag>.json and a log next to it.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import corpora  # noqa: E402
import m3lib  # noqa: E402
import vstats  # noqa: E402

SEED = m3lib.SEED
OUT = HERE.parent / "data"
OUT.mkdir(parents=True, exist_ok=True)
NPERM_OBS = 999
NPERM_GEN = 99
R_GEN = 200


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def load(cid, full=False):
    lines = [ln for ln in corpora.load_corpus(cid, full=full) if len(ln) >= 2]
    vocab = sorted({w for ln in lines for w in ln})
    vindex = {w: i for i, w in enumerate(vocab)}
    lines_idx = [np.array([vindex[w] for w in ln], dtype=np.int64) for ln in lines]
    if cid == "LATIN":
        glyphs = [list(w) for w in vocab]
    else:
        glyphs = [vstats.split_glyphs(w) for w in vocab]
    return lines_idx, vocab, glyphs


def summarise(values):
    v = np.asarray(values, dtype=float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)),
            "q025": float(np.percentile(v, 2.5)), "q975": float(np.percentile(v, 97.5)),
            "min": float(v.min()), "max": float(v.max()), "n": int(len(v))}


def evaluate(stats, n_perm, rng):
    d = stats.sdep(n_perm, rng)
    return {"sdep_delta": d["delta"], "sdep_obs": d["obs"],
            "sdep_null_mean": d["null_mean"], "sdep_p": d["p"],
            "break_delta": stats.break_mi(n_perm, rng)["delta"],
            **stats.position_nmi(), **stats.line_final_register()}


def psm_replicates(space, T, E, lines_idx, mode, R, tag, corpus_id, vocab, glyphs,
                   n_lines):
    import zlib
    tag_id = zlib.crc32(tag.encode()) % 100000
    E_cdf = m3lib.cdf_rows(E)
    reps = []
    for r in range(R):
        rng = np.random.default_rng([SEED, space.K, tag_id, r, corpus_id])
        if mode == "fixed":
            state_lines = m3lib.fixed_state_lines(space, lines_idx)
        else:
            state_lines = m3lib.generate_state_lines(space, T, n_lines, rng)
        word_lines = [m3lib.sample_words(st, E_cdf, rng) for st in state_lines]
        types = np.concatenate(word_lines)
        st = m3lib.Stats(types, word_lines, vocab, glyphs)
        prng = np.random.default_rng([SEED, 1000, space.K, tag_id, r, corpus_id])
        reps.append(evaluate(st, NPERM_GEN, prng))
        if (r + 1) % 50 == 0:
            log(f"    {tag}: {r + 1}/{R}")
    return reps


def pack_reps(reps):
    keys = reps[0].keys()
    return {k: summarise([x[k] for x in reps]) for k in keys}


def bigram_control(lines_idx, vocab, glyphs, R, corpus_id):
    """LAD-1: first-order word Markov, 0.8 bigram + 0.2 unigram backoff."""
    V = len(vocab)
    uni = np.bincount(np.concatenate(lines_idx), minlength=V).astype(np.float64)
    uni /= uni.sum()
    uni_cdf = np.cumsum(uni)
    uni_cdf[-1] = 1.0
    rows = {}
    init = np.bincount(np.array([ln[0] for ln in lines_idx]), minlength=V).astype(np.float64)
    init /= init.sum()
    init_cdf = np.cumsum(init)
    init_cdf[-1] = 1.0
    for ln in lines_idx:
        for a, b in zip(ln[:-1], ln[1:]):
            rows.setdefault(int(a), []).append(int(b))
    row_t = {}
    for a, bs in rows.items():
        c = np.bincount(bs, minlength=V).astype(np.float64)
        c /= c.sum()
        row_t[a] = (np.nonzero(c)[0], np.cumsum(c[c > 0]))
    reps = []
    for r in range(R):
        rng = np.random.default_rng([SEED, 77, r, corpus_id])
        wl = []
        for ln in lines_idx:
            n = len(ln)
            out = np.empty(n, dtype=np.int64)
            out[0] = np.searchsorted(init_cdf, rng.random())
            for i in range(1, n):
                prev = int(out[i - 1])
                if prev in row_t and rng.random() < 0.8:
                    tg, cd = row_t[prev]
                    out[i] = tg[np.searchsorted(cd, rng.random() * cd[-1])]
                else:
                    out[i] = np.searchsorted(uni_cdf, rng.random())
            wl.append(out)
        types = np.concatenate(wl)
        st = m3lib.Stats(types, wl, vocab, glyphs)
        prng = np.random.default_rng([SEED, 1077, r, corpus_id])
        reps.append(evaluate(st, NPERM_GEN, prng))
        if (r + 1) % 25 == 0:
            log(f"    LAD-1: {r + 1}/{R}")
    return reps


def shuffle_control(lines_idx, vocab, glyphs, R, corpus_id):
    reps = []
    for r in range(R):
        rng = np.random.default_rng([SEED, 99, r, corpus_id])
        wl = [rng.permutation(ln) for ln in lines_idx]
        types = np.concatenate(wl)
        st = m3lib.Stats(types, wl, vocab, glyphs)
        prng = np.random.default_rng([SEED, 1099, r, corpus_id])
        reps.append(evaluate(st, NPERM_GEN, prng))
    return reps


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "ZL"
    full = which.endswith("_full")
    cid = which[:-5] if full else which
    if which == "bench":
        cid = "ZL"
    corpus_id = {"ZL": 1, "IT": 2, "LATIN": 3}.get(cid, 0)
    lines_idx, vocab, glyphs = load(cid, full=full)
    n_lines = len(lines_idx)
    log(f"{which}: {sum(len(x) for x in lines_idx)} tokens, {n_lines} lines, {len(vocab)} types")

    st_obs = m3lib.Stats(np.concatenate(lines_idx), lines_idx, vocab, glyphs)
    observed = evaluate(st_obs, NPERM_OBS, np.random.default_rng([SEED, 7, corpus_id]))
    log(f"observed: sdep {observed['sdep_delta']:.4f}  NMI3 {observed['NMI3']:.4f}  "
        f"LR_MI {observed['LR_MI']:.4f}")

    if which == "bench":
        return

    if full:
        spaces = ["S5"]
        modes = ["rand"]
        R = 100
    elif cid == "ZL":
        spaces = ["S3", "S5", "S8"]
        modes = ["fixed", "rand", "sticky"]
        R = R_GEN
    else:
        spaces = ["S5"]
        modes = ["fixed", "rand"]
        R = R_GEN

    results = {"corpus": which, "observed": observed,
               "N_tokens": int(sum(len(x) for x in lines_idx)),
               "N_lines": int(n_lines), "V": int(len(vocab)), "R": R,
               "n_perm_obs": NPERM_OBS, "n_perm_gen": NPERM_GEN, "psm": {}}

    for space_name in spaces:
        space = m3lib.SPACES[space_name]
        E = m3lib.emission_matrices(space, lines_idx, len(vocab))
        for mode in modes:
            T = m3lib.transition_matrix(space, lines_idx, sticky=(mode == "sticky"))
            tag = f"{space_name}_{mode}"
            log(f"{tag}: generating {R} replicates")
            reps = psm_replicates(space, T, E, lines_idx, mode, R, tag, corpus_id,
                                  vocab, glyphs, n_lines)
            results["psm"][tag] = {"summary": pack_reps(reps),
                                  "reps": [{k: x[k] for k in ("sdep_delta", "NMI3", "NMI5", "LR_MI", "LR_JSD")}
                                           for x in reps]}
            log(f"{tag}: sdep {results['psm'][tag]['summary']['sdep_delta']['mean']:.4f} "
                f"[{results['psm'][tag]['summary']['sdep_delta']['q025']:.4f}, "
                f"{results['psm'][tag]['summary']['sdep_delta']['q975']:.4f}]")

    if cid == "ZL" and not full:
        log(f"LAD-1: {R} replicates")
        reps = bigram_control(lines_idx, vocab, glyphs, R, corpus_id)
        results["lad1"] = {"summary": pack_reps(reps),
                           "reps": [{k: x[k] for k in ("sdep_delta", "NMI3", "LR_MI")} for x in reps]}
        log(f"LAD-1: sdep {results['lad1']['summary']['sdep_delta']['mean']:.4f}")
        log("NC-1: shuffle control")
        reps = shuffle_control(lines_idx, vocab, glyphs, 100, corpus_id)
        results["nc1"] = {"summary": pack_reps(reps)}
        log(f"NC-1: sdep {results['nc1']['summary']['sdep_delta']['mean']:.4f}")

    out = OUT / f"results_{which}.json"
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=1)
    log(f"wrote {out}")


if __name__ == "__main__":
    main()
