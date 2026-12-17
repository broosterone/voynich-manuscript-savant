#!/usr/bin/env python3
"""G3 positional null: does position-specific word choice explain within-line MI?

Pre-registration: ../PRE-REGISTRATION.md.
All outputs are written to ../data/ (never outside this workstream folder).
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
import vstats  # noqa: E402

SEED = 20261216
R_GEN = 200
R_FULL = 50
NPERM_OBS = 999
NPERM_GEN = 99
NBOOT = 1000
OUT = HERE.parent / "data"
OUT.mkdir(parents=True, exist_ok=True)

POS_NAMES = ("first", "middle", "last")
STRATA = {(0, 1): "first->middle", (1, 1): "middle->middle",
          (1, 2): "middle->last", (0, 2): "first->last"}


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


class Corpus:
    """Type-indexed representation; line structure preserved."""

    def __init__(self, cid, lines):
        self.cid = cid
        self.lines = [list(ln) for ln in lines]
        self.vocab = sorted({w for ln in self.lines for w in ln})
        self.vindex = {w: i for i, w in enumerate(self.vocab)}
        self.V = len(self.vocab)
        self.lines_idx = [np.array([self.vindex[w] for w in ln], dtype=np.int64) for ln in self.lines]
        self.flat = np.concatenate(self.lines_idx)
        self.N = len(self.flat)

        # position of every token: 0 first, 1 middle, 2 last (lines are n>=2)
        pos = []
        for ln in self.lines_idx:
            n = len(ln)
            for i in range(n):
                pos.append(0 if i == 0 else (2 if i == n - 1 else 1))
        self.pos = np.array(pos, dtype=np.int64)

        # glyphs per word type
        if cid == "LATIN":
            self.glyphs = [list(w) for w in self.vocab]
        else:
            self.glyphs = [vstats.split_glyphs(w) for w in self.vocab]

        gvocab = {}
        first = np.empty(self.V, dtype=np.int64)
        last = np.empty(self.V, dtype=np.int64)
        for t, gs in enumerate(self.glyphs):
            first[t] = gvocab.setdefault(gs[0], len(gvocab))
            last[t] = gvocab.setdefault(gs[-1], len(gvocab))
        self.first, self.last, self.k = first, last, len(gvocab)

        # h2 matrices: pair (g_i, g_{i+1}) and prev g_i counts per word type
        pair_ids, prev_ids = {}, {}
        pairs = []
        prevs = []
        for t, gs in enumerate(self.glyphs):
            pc = {}
            for x, y in zip(gs, gs[1:]):
                pc[(x, y)] = pc.get((x, y), 0) + 1
            for key, c in pc.items():
                pairs.append((t, pair_ids.setdefault(key, len(pair_ids)), c))
            qc = {}
            for x in gs[:-1]:
                qc[x] = qc.get(x, 0) + 1
            for key, c in qc.items():
                prevs.append((t, prev_ids.setdefault(key, len(prev_ids)), c))
        self.pair_mat = np.zeros((self.V, max(1, len(pair_ids))), dtype=np.float64)
        for t, j, c in pairs:
            self.pair_mat[t, j] = c
        self.prev_mat = np.zeros((self.V, max(1, len(prev_ids))), dtype=np.float64)
        for t, j, c in prevs:
            self.prev_mat[t, j] = c

        # pair structures
        self.pi, self.pj, self.groups = vstats.boundary_pairs(self.lines_idx)
        self.bpi, self.bpj = vstats.break_pairs(self.lines_idx)
        self.pair_pos = np.stack([self.pos[self.pi], self.pos[self.pj]], axis=1)
        self.stratum = np.array(
            [list(STRATA).index((int(x), int(y))) for x, y in self.pair_pos], dtype=np.int64)
        self.stratum_names = [STRATA[s] for s in STRATA]

    # ------------------------------------------------------------------
    def counts_of(self, types):
        return np.bincount(types, minlength=self.V)

    def h2_hword(self, types):
        c = self.counts_of(types).astype(np.float64)
        hw = vstats.entropy(c)
        v = float((c > 0).sum())
        hw_mm = hw + (v - 1) / (2 * c.sum() * np.log(2)) if c.sum() else float("nan")
        h2 = vstats.entropy(c @ self.pair_mat) - vstats.entropy(c @ self.prev_mat)
        return h2, hw, hw_mm

    def stats(self, types, n_perm, rng):
        h2, hw, hw_mm = self.h2_hword(types)
        a = self.last[types[self.pi]]
        b = self.first[types[self.pj]]
        within = vstats.delta_mi(a, b, self.k, n_perm, rng, groups=self.groups)
        a2 = self.last[types[self.bpi]]
        b2 = self.first[types[self.bpj]]
        brk = vstats.delta_mi(a2, b2, self.k, n_perm, rng)
        return {"h2": h2, "H_word": hw, "H_word_mm": hw_mm, "mi_within": within, "mi_break": brk}

    def pos_probs(self):
        probs = []
        for p in range(3):
            c = self.counts_of(self.flat[self.pos == p]).astype(np.float64)
            probs.append(c / c.sum())
        return probs

    def global_probs(self):
        c = self.counts_of(self.flat).astype(np.float64)
        return c / c.sum()

    def generate(self, probs, rng, positional=True):
        out = np.empty(self.N, dtype=np.int64)
        if positional:
            for p in range(3):
                m = self.pos == p
                out[m] = rng.choice(self.V, size=int(m.sum()), p=probs[p])
        else:
            out[:] = rng.choice(self.V, size=self.N, p=probs)
        return out

    def stratum_raw_mi(self, types):
        a = self.last[types[self.pi]]
        b = self.first[types[self.pj]]
        out = {}
        for s, name in enumerate(self.stratum_names):
            m = self.stratum == s
            out[name] = {"n_pairs": int(m.sum()),
                         "I": vstats.mi_pairs(a[m], b[m], self.k) if m.sum() else 0.0}
        return out

    def stratum_delta(self, types, n_perm, rng):
        a = self.last[types[self.pi]]
        b = self.first[types[self.pj]]
        out = {}
        for s, name in enumerate(self.stratum_names):
            m = self.stratum == s
            if m.sum() < 10:
                out[name] = {"n_pairs": int(m.sum()), "delta": float("nan")}
                continue
            d = vstats.delta_mi(a[m], b[m], self.k, n_perm, rng)
            out[name] = {"n_pairs": int(m.sum()), "delta": d["delta"], "p": d["p"]}
        return out

    def bootstrap_within(self, n_boot, rng, n_perm=19):
        """Line-resampled CI of the within-line Delta, permutation-corrected per resample."""
        d_full = vstats.delta_mi(self.last[self.flat[self.pi]], self.first[self.flat[self.pj]],
                                 self.k, NPERM_OBS, rng, groups=self.groups)
        nl = len(self.lines_idx)
        vals = np.empty(n_boot)
        for j in range(n_boot):
            pick = rng.integers(0, nl, size=nl)
            a_parts, b_parts, g_parts = [], [], []
            for gi, li in enumerate(pick):
                ln = self.lines_idx[li]
                if len(ln) < 2:
                    continue
                a_parts.append(self.last[ln[:-1]])
                b_parts.append(self.first[ln[1:]])
                g_parts.append(np.full(len(ln) - 1, gi))
            a = np.concatenate(a_parts)
            b = np.concatenate(b_parts)
            g = np.concatenate(g_parts)
            vals[j] = vstats.delta_mi(a, b, self.k, n_perm, rng, groups=g)["delta"]
        return {"delta": d_full["delta"], "ci95": [float(np.percentile(vals, 2.5)),
                                                   float(np.percentile(vals, 97.5))],
                "mean": float(vals.mean()), "n_boot": n_boot, "n_perm_per_boot": n_perm}

    def halfsampling_within(self, n_sub, rng, frac=0.5, n_perm=9):
        """Half-sampling calibration: Delta on n/2 lines without replacement.

        SD of the half-sample estimate is sqrt(2) x the full-sample SE for a
        smooth statistic, so SE_full = SD_half * sqrt(frac) and the 95% CI is
        Delta_full +/- 1.96 SE_full. Unlike the bootstrap, this has no
        duplicated-line bias.
        """
        d_full = vstats.delta_mi(self.last[self.flat[self.pi]], self.first[self.flat[self.pj]],
                                 self.k, NPERM_OBS, rng, groups=self.groups)["delta"]
        nl = len(self.lines_idx)
        m = int(frac * nl)
        vals = np.empty(n_sub)
        for j in range(n_sub):
            pick = rng.choice(nl, size=m, replace=False)
            a_parts, b_parts, g_parts = [], [], []
            for gi, li in enumerate(pick):
                ln = self.lines_idx[li]
                if len(ln) < 2:
                    continue
                a_parts.append(self.last[ln[:-1]])
                b_parts.append(self.first[ln[1:]])
                g_parts.append(np.full(len(ln) - 1, gi))
            a = np.concatenate(a_parts)
            b = np.concatenate(b_parts)
            g = np.concatenate(g_parts)
            vals[j] = vstats.delta_mi(a, b, self.k, n_perm, rng, groups=g)["delta"]
        se = float(vals.std(ddof=1) * np.sqrt(frac))
        return {"delta": d_full, "mean_half": float(vals.mean()),
                "sd_half": float(vals.std(ddof=1)), "se_full": se,
                "ci95": [d_full - 1.96 * se, d_full + 1.96 * se],
                "n_sub": n_sub, "frac": frac, "n_perm_per_sub": n_perm}


def summarise(values):
    v = np.asarray(values, dtype=float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)),
            "q025": float(np.percentile(v, 2.5)), "q975": float(np.percentile(v, 97.5)),
            "min": float(v.min()), "max": float(v.max()), "n": int(len(v))}


def analyse(cid, lines, r_gen, tag, light=False):
    c = Corpus(cid, lines)
    log(f"{cid}: V={c.V} N={c.N} lines={len(c.lines_idx)} pairs={len(c.pi)} breaks={len(c.bpi)}")
    rng = np.random.default_rng(SEED)
    obs = c.stats(c.flat, NPERM_OBS, rng)

    probs_pos = c.pos_probs()
    probs_uni = c.global_probs()

    pos_reps, uni_reps = [], []
    for r in range(r_gen):
        rng_r = np.random.default_rng(SEED + 1 + r)
        t = c.generate(probs_pos, rng_r)
        pos_reps.append(c.stats(t, NPERM_GEN, rng_r))
        rng_r = np.random.default_rng(SEED + 100000 + r)
        t = c.generate(probs_uni, rng_r, positional=False)
        uni_reps.append(c.stats(t, NPERM_GEN, rng_r))
        if (r + 1) % 50 == 0:
            log(f"{cid}: {r + 1}/{r_gen} replicates")

    if light:
        def pack_only(reps):
            return {
                "h2": summarise([x["h2"] for x in reps]),
                "H_word": summarise([x["H_word"] for x in reps]),
                "H_word_mm": summarise([x["H_word_mm"] for x in reps]),
                "mi_within": summarise([x["mi_within"]["delta"] for x in reps]),
                "mi_within_null_mean": summarise([x["mi_within"]["null_mean"] for x in reps]),
                "mi_break": summarise([x["mi_break"]["delta"] for x in reps]),
            }
        return {
            "corpus": cid, "tag": tag,
            "N_tokens": int(c.N), "N_lines": int(len(c.lines_idx)), "V": int(c.V),
            "n_within_pairs": int(len(c.pi)), "n_break_pairs": int(len(c.bpi)),
            "position_counts": {POS_NAMES[p]: int((c.pos == p).sum()) for p in range(3)},
            "observed": obs, "pos": pack_only(pos_reps), "uni": pack_only(uni_reps),
        }

    # stratum decomposition: observed raw + POS/UNI mean raw
    strata_obs = c.stratum_raw_mi(c.flat)
    strata_pos = [c.stratum_raw_mi(c.generate(probs_pos, np.random.default_rng(SEED + 1 + r)))
                  for r in range(min(100, r_gen))]
    strata_uni = [c.stratum_raw_mi(c.generate(probs_uni, np.random.default_rng(SEED + 100000 + r), positional=False))
                  for r in range(min(100, r_gen))]

    def strata_mean(reps):
        out = {}
        for name in c.stratum_names:
            out[name] = {"I_mean": float(np.mean([x[name]["I"] for x in reps])),
                         "I_q025": float(np.percentile([x[name]["I"] for x in reps], 2.5)),
                         "I_q975": float(np.percentile([x[name]["I"] for x in reps], 97.5)),
                         "n_pairs": strata_obs[name]["n_pairs"]}
        return out

    rng_s = np.random.default_rng(SEED + 7)
    strata_delta = c.stratum_delta(c.flat, NPERM_OBS, rng_s)
    total_pairs = sum(x["n_pairs"] for x in strata_obs.values())
    residual = sum((strata_obs[n]["n_pairs"] / total_pairs) * strata_delta[n]["delta"]
                   for n in c.stratum_names if np.isfinite(strata_delta[n]["delta"]))

    boot = c.bootstrap_within(NBOOT, np.random.default_rng(SEED + 11))
    half = c.halfsampling_within(NBOOT, np.random.default_rng(SEED + 13))

    def pack(reps):
        return {
            "h2": summarise([x["h2"] for x in reps]),
            "H_word": summarise([x["H_word"] for x in reps]),
            "H_word_mm": summarise([x["H_word_mm"] for x in reps]),
            "mi_within": summarise([x["mi_within"]["delta"] for x in reps]),
            "mi_within_null_mean": summarise([x["mi_within"]["null_mean"] for x in reps]),
            "mi_break": summarise([x["mi_break"]["delta"] for x in reps]),
        }

    res = {
        "corpus": cid, "tag": tag,
        "N_tokens": int(c.N), "N_lines": int(len(c.lines_idx)), "V": int(c.V),
        "n_within_pairs": int(len(c.pi)), "n_break_pairs": int(len(c.bpi)),
        "position_counts": {POS_NAMES[p]: int((c.pos == p).sum()) for p in range(3)},
        "observed": obs,
        "pos": pack(pos_reps),
        "uni": pack(uni_reps),
        "strata_observed": strata_obs,
        "strata_pos": strata_mean(strata_pos),
        "strata_uni": strata_mean(strata_uni),
        "strata_delta_observed": strata_delta,
        "residual_delta": float(residual),
        "bootstrap_within": boot,
        "halfsampling_within": half,
        "replicates": [
            {"generator": "POS", "r": r, "h2": pos_reps[r]["h2"], "H_word": pos_reps[r]["H_word"],
             "H_word_mm": pos_reps[r]["H_word_mm"],
             "mi_within": pos_reps[r]["mi_within"]["delta"],
             "mi_break": pos_reps[r]["mi_break"]["delta"]} for r in range(r_gen)
        ] + [
            {"generator": "UNI", "r": r, "h2": uni_reps[r]["h2"], "H_word": uni_reps[r]["H_word"],
             "H_word_mm": uni_reps[r]["H_word_mm"],
             "mi_within": uni_reps[r]["mi_within"]["delta"],
             "mi_break": uni_reps[r]["mi_break"]["delta"]} for r in range(r_gen)
        ],
    }
    return res


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "main"
    results = {}
    if which == "main":
        for cid in ("ZL", "IT", "LATIN"):
            lines = [ln for ln in corpora.load_corpus(cid) if len(ln) >= 2]
            results[cid] = analyse(cid, lines, R_GEN, "sample20k")
    elif which == "full":
        for cid in ("ZL", "IT"):
            lines = [ln for ln in corpora.load_corpus(cid, full=True) if len(ln) >= 2]
            results[cid] = analyse(cid, lines, R_FULL, "fullsize", light=True)
    else:
        raise SystemExit(f"unknown run {which}")

    out = OUT / f"results_{which}.json"
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=1, sort_keys=True)
    log(f"wrote {out}")


if __name__ == "__main__":
    main()
