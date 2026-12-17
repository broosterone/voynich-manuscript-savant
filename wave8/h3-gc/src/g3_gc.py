"""H3 GC replication of G3 (positional generator null).

Definitions, thresholds and estimator code are taken from
wave7/g3-positional-null/src/{g3,vstats,corpora}.py; only corpus loading and
the glyph splitting are parametrised. See ../PRE-REGISTRATION.md.
"""
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from h3lib import (  # noqa: E402
    CLEAN_EVA, gc_inventory, load_map, load_p_lines,
)

SEED = 20261216
R_GEN = 200
R_FULL = 50
NPERM_OBS = 999
NPERM_GEN = 99
TARGET = 20000
OUT = HERE.parent / "data"

POS_NAMES = ("first", "middle", "last")
STRATA = {(0, 1): "first->middle", (1, 1): "middle->middle",
          (1, 2): "middle->last", (0, 2): "first->last"}
MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def split_glyphs(word):
    out, i = [], 0
    while i < len(word):
        for m in MULTI:
            if word.startswith(m, i):
                out.append(m)
                i += len(m)
                break
        else:
            out.append(word[i])
            i += 1
    return out


def entropy(counts):
    c = np.asarray(counts, dtype=np.float64)
    n = c.sum()
    if n <= 0:
        return 0.0
    p = c[c > 0] / n
    return float(-(p * np.log2(p)).sum())


def mi_pairs(x, y, k):
    n = len(x)
    if n == 0:
        return 0.0
    joint = np.bincount(x * k + y, minlength=k * k).reshape(k, k).astype(np.float64)
    p = joint / n
    px = p.sum(axis=1)
    py = p.sum(axis=0)
    outer = np.outer(px, py)
    mask = p > 0
    return float(np.sum(p[mask] * np.log2(p[mask] / outer[mask])))


def boundary_pairs(lines):
    pi, pj, g = [], [], []
    offset = 0
    for li, ln in enumerate(lines):
        n = len(ln)
        for i in range(n - 1):
            pi.append(offset + i)
            pj.append(offset + i + 1)
            g.append(li)
        offset += n
    return (np.array(pi, dtype=np.int64), np.array(pj, dtype=np.int64),
            np.array(g, dtype=np.int64))


def break_pairs(lines):
    pi, pj = [], []
    offset = 0
    starts = []
    for ln in lines:
        starts.append(offset)
        offset += len(ln)
    for j in range(len(lines) - 1):
        pi.append(starts[j] + len(lines[j]) - 1)
        pj.append(starts[j + 1])
    return np.array(pi, dtype=np.int64), np.array(pj, dtype=np.int64)


def within_group_shuffle(values, groups, rng):
    o1 = np.lexsort((rng.random(len(values)), groups))
    o2 = np.lexsort((rng.random(len(values)), groups))
    out = np.empty_like(values)
    out[o1] = values[o2]
    return out


def delta_mi(a, b, k, n_perm, rng, groups=None):
    obs = mi_pairs(a, b, k)
    null = np.empty(n_perm, dtype=np.float64)
    if groups is None:
        for i in range(n_perm):
            null[i] = mi_pairs(a, rng.permutation(b), k)
    else:
        for i in range(n_perm):
            null[i] = mi_pairs(a, within_group_shuffle(b, groups, rng), k)
    return {"obs": float(obs), "null_mean": float(null.mean()),
            "null_sd": float(null.std(ddof=1)) if n_perm > 1 else float("nan"),
            "delta": float(obs - null.mean()),
            "p": float((1.0 + np.sum(null >= obs)) / (n_perm + 1.0)),
            "n_perm": int(n_perm)}


def eva_suffix_class(word):
    for s in ["edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in"]:
        if word.endswith(s):
            return s
    return "other"


class Corpus:
    """Type-indexed representation; line structure preserved."""

    def __init__(self, cid, lines, glyph_mode="eva"):
        self.cid = cid
        self.lines = [list(ln) for ln in lines]
        self.vocab = sorted({w for ln in self.lines for w in ln})
        self.vindex = {w: i for i, w in enumerate(self.vocab)}
        self.V = len(self.vocab)
        self.lines_idx = [np.array([self.vindex[w] for w in ln], dtype=np.int64)
                          for ln in self.lines]
        self.flat = np.concatenate(self.lines_idx)
        self.N = len(self.flat)

        pos = []
        for ln in self.lines_idx:
            n = len(ln)
            for i in range(n):
                pos.append(0 if i == 0 else (2 if i == n - 1 else 1))
        self.pos = np.array(pos, dtype=np.int64)

        if glyph_mode == "char":
            self.glyphs = [list(w) for w in self.vocab]
        else:
            self.glyphs = [split_glyphs(w) for w in self.vocab]

        gvocab = {}
        first = np.empty(self.V, dtype=np.int64)
        last = np.empty(self.V, dtype=np.int64)
        for t, gs in enumerate(self.glyphs):
            first[t] = gvocab.setdefault(gs[0], len(gvocab))
            last[t] = gvocab.setdefault(gs[-1], len(gvocab))
        self.first, self.last, self.k = first, last, len(gvocab)

        pair_ids, prev_ids = {}, {}
        pairs, prevs = [], []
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

        self.pi, self.pj, self.groups = boundary_pairs(self.lines_idx)
        self.bpi, self.bpj = break_pairs(self.lines_idx)
        self.pair_pos = np.stack([self.pos[self.pi], self.pos[self.pj]], axis=1)
        self.stratum = np.array(
            [list(STRATA).index((int(x), int(y))) for x, y in self.pair_pos], dtype=np.int64)
        self.stratum_names = [STRATA[s] for s in STRATA]

    def counts_of(self, types):
        return np.bincount(types, minlength=self.V)

    def h2_hword(self, types):
        c = self.counts_of(types).astype(np.float64)
        hw = entropy(c)
        v = float((c > 0).sum())
        hw_mm = hw + (v - 1) / (2 * c.sum() * np.log(2)) if c.sum() else float("nan")
        h2 = entropy(c @ self.pair_mat) - entropy(c @ self.prev_mat)
        return h2, hw, hw_mm

    def stats(self, types, n_perm, rng):
        h2, hw, hw_mm = self.h2_hword(types)
        a = self.last[types[self.pi]]
        b = self.first[types[self.pj]]
        within = delta_mi(a, b, self.k, n_perm, rng, groups=self.groups)
        a2 = self.last[types[self.bpi]]
        b2 = self.first[types[self.bpj]]
        brk = delta_mi(a2, b2, self.k, n_perm, rng)
        return {"h2": h2, "H_word": hw, "H_word_mm": hw_mm,
                "mi_within": within, "mi_break": brk}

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
                         "I": mi_pairs(a[m], b[m], self.k) if m.sum() else 0.0}
        return out

    def position_nmi(self, types):
        """B6-style suffix class x position NMI (G3 validation check)."""
        toks = [self.vocab[t] for t in types]
        cls = [eva_suffix_class(t) for t in toks]
        cmap = {v: i for i, v in enumerate(sorted(set(cls)))}
        ci = np.array([cmap[c] for c in cls], dtype=np.int64)
        table = np.zeros((len(cmap), 3), dtype=np.float64)
        for c, p in zip(ci, self.pos):
            table[c, p] += 1
        n = table.sum()
        p = table / n
        pr = p.sum(1, keepdims=True)
        pc = p.sum(0, keepdims=True)
        mask = p > 0
        mi = float(np.sum(p[mask] * np.log2(p[mask] / (pr @ pc)[mask])))
        h = entropy(table.sum(1))
        return mi / h if h else 0.0


def summarise(values):
    v = np.asarray(values, dtype=float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)),
            "q025": float(np.percentile(v, 2.5)), "q975": float(np.percentile(v, 97.5)),
            "min": float(v.min()), "max": float(v.max()), "n": int(len(v))}


def verdict(delta_obs, delta_pos, margin=0.01):
    if abs(delta_pos - delta_obs) <= margin:
        return "EXPLAINED"
    if delta_pos < delta_obs - margin:
        return "UNDER-EXPLAINED"
    return "OVERSHOOT"


def analyse(cid, lines, r_gen, tag, glyph_mode="eva", strata=False):
    c = Corpus(cid, lines, glyph_mode)
    log(f"{cid}: V={c.V} N={c.N} lines={len(c.lines_idx)} pairs={len(c.pi)} breaks={len(c.bpi)}")
    rng = np.random.default_rng(SEED)
    obs = c.stats(c.flat, NPERM_OBS, rng)
    nmi_obs = c.position_nmi(c.flat)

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

    def pack(reps):
        return {"h2": summarise([x["h2"] for x in reps]),
                "H_word": summarise([x["H_word"] for x in reps]),
                "H_word_mm": summarise([x["H_word_mm"] for x in reps]),
                "mi_within": summarise([x["mi_within"]["delta"] for x in reps]),
                "mi_within_null_mean": summarise([x["mi_within"]["null_mean"] for x in reps]),
                "mi_break": summarise([x["mi_break"]["delta"] for x in reps]),
                "mi_within_obs_raw": summarise([x["mi_within"]["obs"] for x in reps])}

    res = {"corpus": cid, "tag": tag, "glyph_mode": glyph_mode,
           "N_tokens": int(c.N), "N_lines": int(len(c.lines_idx)), "V": int(c.V),
           "n_within_pairs": int(len(c.pi)), "n_break_pairs": int(len(c.bpi)),
           "position_counts": {POS_NAMES[p]: int((c.pos == p).sum()) for p in range(3)},
           "observed": obs, "pos": pack(pos_reps), "uni": pack(uni_reps),
           "position_nmi": {"observed": nmi_obs,
                            "pos_mean": float(np.mean([
                                c.position_nmi(c.generate(probs_pos,
                                                          np.random.default_rng(SEED + 1 + r)))
                                for r in range(min(100, r_gen))]))},
           "verdict_mi_within": verdict(obs["mi_within"]["delta"],
                                        float(np.mean([x["mi_within"]["delta"] for x in pos_reps])))}
    if strata:
        so = c.stratum_raw_mi(c.flat)
        sp = [c.stratum_raw_mi(c.generate(probs_pos, np.random.default_rng(SEED + 1 + r)))
              for r in range(min(100, r_gen))]
        res["strata_observed"] = so
        res["strata_pos"] = {name: {"I_mean": float(np.mean([x[name]["I"] for x in sp])),
                                    "I_q025": float(np.percentile([x[name]["I"] for x in sp], 2.5)),
                                    "I_q975": float(np.percentile([x[name]["I"] for x in sp], 97.5)),
                                    "n_pairs": so[name]["n_pairs"]}
                             for name in c.stratum_names}
    return res


def load_zl():
    """C4/G3 preprocessing: apostrophes removed, only pure [a-z]+ tokens kept."""
    out = []
    for toks in load_p_lines(HERE.parent / "data" / "ZL3b-n.txt", lowercase=True):
        c = [t.replace("'", "") for t in toks]
        c = [t for t in c if re.fullmatch(r"[a-z]+", t)]
        if c:
            out.append(c)
    return out


def load_gc(mp, alpha, mode):
    lines = load_p_lines(HERE.parent / "data" / "GC2a-n.txt", lowercase=False)
    out = []
    for toks in lines:
        toks2 = []
        for t in toks:
            if "?" in t or "@" in t:
                continue
            if mode == "mapped":
                m = "".join(mp.get(c, "") for c in t)
                if m and CLEAN_EVA.match(m):
                    toks2.append(m)
            else:
                if t and len(t) <= 20 and all(c in alpha for c in t):
                    toks2.append(t)
        if toks2:
            out.append(toks2)
    return out


def take_sample(lines, target=TARGET):
    out, n = [], 0
    for ln in lines:
        out.append(list(ln))
        n += len(ln)
        if n >= target:
            break
    return out, n


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "main"
    mp = load_map(HERE.parent / "data" / "v101_map_raw.json")
    gc_raw = load_p_lines(HERE.parent / "data" / "GC2a-n.txt", lowercase=False)
    alpha = gc_inventory(gc_raw)
    results = {}
    if which == "main":
        jobs = [("ZL", load_zl(), "eva"), ("GCm", load_gc(mp, alpha, "mapped"), "eva"),
                ("GCn", load_gc(mp, alpha, "native"), "char")]
        for cid, lines, mode in jobs:
            sample, n = take_sample(lines)
            sample = [ln for ln in sample if len(ln) >= 2]
            log(f"{cid}: sample tokens~{n} kept_lines={len(sample)}")
            results[cid] = analyse(cid, sample, R_GEN, "sample20k", glyph_mode=mode,
                                   strata=(cid != "GCn"))
    elif which == "full":
        jobs = [("ZL", load_zl(), "eva"),
                ("GCm", load_gc(mp, alpha, "mapped"), "eva"),
                ("GCn", load_gc(mp, alpha, "native"), "char")]
        for cid, lines, mode in jobs:
            lines = [ln for ln in lines if len(ln) >= 2]
            results[cid] = analyse(cid + "_full", lines, R_FULL, "fullsize", glyph_mode=mode)
    else:
        raise SystemExit(f"unknown run {which}")
    out = OUT / f"g3_results_{which}.json"
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=1, sort_keys=True)
    log(f"wrote {out}")


if __name__ == "__main__":
    main()
