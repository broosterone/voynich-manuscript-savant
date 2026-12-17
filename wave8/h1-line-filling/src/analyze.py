#!/usr/bin/env python3
"""H1 line-filling: observed statistics and packing-generator replicates.

Pre-registration: ../PRE-REGISTRATION.md. Writes only to ../data/.
Usage: python3 analyze.py [--quick] [--jobs N]
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import h1lib  # noqa: E402
import vstats  # noqa: E402

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
OUT = HERE.parent / "data"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261216
R_GEN = 200
NPERM_OBS = 999
NPERM_GEN = 99
VARIANTS = ("cut", "over", "len", "uni")


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def summarize(vals):
    a = np.asarray(vals, dtype=np.float64)
    return {"mean": float(a.mean()), "sd": float(a.std(ddof=1)) if len(a) > 1 else 0.0,
            "p2.5": float(np.percentile(a, 2.5)), "p97.5": float(np.percentile(a, 97.5)),
            "min": float(a.min()), "max": float(a.max()), "n": int(len(a))}


def core_stats(lines, lex, n_perm, rng):
    return {
        "register": h1lib.register_stats(lines, lex),
        "pos_nmi3": h1lib.pos_nmi3(lines, lex),
        "sdep": h1lib.sdep_stats(lines, lex, n_perm, rng),
        "h2": h1lib.h2_stat(lines, lex),
    }


def gen_uni(lex, obs_lines, rng):
    out = []
    for arr in obs_lines:
        clean = arr >= 0
        ws = h1lib._draw_unigram(lex, int(clean.sum()), rng)
        new = np.full(len(arr), -1, dtype=np.int64)
        new[clean] = ws
        out.append(new)
    return out


def mean_len_by_pos(lines, lex):
    tot = {p: 0.0 for p in h1lib.POSITIONS}
    cnt = {p: 0 for p in h1lib.POSITIONS}
    for arr in lines:
        n = len(arr)
        for i, t in enumerate(arr):
            if t < 0:
                continue
            p = h1lib.position_class(i, n)
            tot[p] += lex.lengths[t]
            cnt[p] += 1
    return {p: (tot[p] / cnt[p] if cnt[p] else float("nan")) for p in h1lib.POSITIONS}


def run_variant(lex, obs_lines, widths, mode, R, nperm, rng, endmark=None):
    reg_V, reg_NMI, reg_Vlm = [], [], []
    ors = {s: [] for s in h1lib.SUFFIX_NAMES}
    nmi3, sdep, h2, nwords, width_ok = [], [], [], [], []
    reg_noend = []
    for _ in range(R):
        if mode == "uni":
            lines = gen_uni(lex, obs_lines, rng)
        else:
            lines = h1lib.gen_lines(lex, widths, rng, mode=mode)
        nwords.append(float(np.mean([len(a) for a in lines])))
        if mode in ("cut", "len"):
            width_ok.append(bool(all(
                (sum(int(lex.lengths[a]) for a in ln) + max(0, len(ln) - 1)) <= W or len(ln) == 1
                for ln, W in zip(lines, widths))))
        s = core_stats(lines, lex, nperm, rng)
        reg = s["register"]
        reg_V.append(reg["V"])
        reg_NMI.append(reg["NMI"])
        reg_Vlm.append(reg["V_last_middle"])
        for suf in h1lib.SUFFIX_NAMES:
            ors[suf].append(reg["OR_last_middle"][suf])
        nmi3.append(s["pos_nmi3"]["NMI"])
        sdep.append(s["sdep"]["delta"])
        h2.append(s["h2"])
        if endmark is not None:
            keep = [a for a, e in zip(lines, endmark) if not e]
            reg_noend.append(h1lib.register_stats(keep, lex)["V"])
    out = {
        "register_V": summarize(reg_V),
        "register_NMI": summarize(reg_NMI),
        "register_V_last_middle": summarize(reg_Vlm),
        "OR_last_middle": {s: summarize(v) for s, v in ors.items()},
        "pos_nmi3": summarize(nmi3),
        "sdep_delta": summarize(sdep),
        "h2": summarize(h2),
        "words_per_line": summarize(nwords),
        "width_rule_ok_all": bool(all(width_ok)) if width_ok else None,
        "mean_len_by_pos": mean_len_by_pos(lines, lex),
    }
    if reg_noend:
        out["register_V_no_end"] = summarize(reg_noend)
    return out


# ------------------------------------------------------------------ workers
def _corpus(name):
    records = h1lib.load_corpus(SHARED / FILES[name], name)
    text = h1lib.Text.observed(records)
    return records, text, h1lib.Lexicon(text)


def worker(task):
    name, mode, width_kind, seed, R, nperm = (task["name"], task["mode"], task["width_kind"],
                                              task["seed"], task["R"], task["nperm"])
    records, text, lex = _corpus(name)
    obs_lines = text.lines
    widths = [r["width"] for r in records]
    if width_kind == "glyphs":
        widths = [sum(len(vstats.split_glyphs(t)) for t in r["tokens"]) + (len(r["tokens"]) - 1)
                  for r in records]
    elif width_kind == "slots":
        widths = [len(a) for a in obs_lines]
    rng = np.random.default_rng(seed)
    if width_kind == "iid":
        widths = list(rng.choice(widths, size=len(widths), replace=True))
    endmark = [r["endmark"] for r in records] if task.get("no_end") else None
    return task["key"], run_variant(lex, obs_lines, widths, mode, R, nperm, rng, endmark)


def main():
    quick = "--quick" in sys.argv
    jobs = 4
    if "--jobs" in sys.argv:
        jobs = int(sys.argv[sys.argv.index("--jobs") + 1])
    R = 3 if quick else R_GEN
    nperm_gen = 9 if quick else NPERM_GEN
    t0 = time.time()
    results = {"meta": {"seed": SEED, "R": R, "nperm_obs": NPERM_OBS,
                        "nperm_gen": nperm_gen, "quick": quick}}

    # ---------------- observed -----------------------------------------------------------------
    results["observed"] = {}
    for name in ("ZL", "IT"):
        log(f"{name}: loading")
        records, text, lex = _corpus(name)
        rng = np.random.default_rng(SEED)
        obs = core_stats(text.lines, lex, NPERM_OBS, rng)
        obs["words_per_line"] = float(np.mean([len(a) for a in text.lines]))
        obs["mean_word_len"] = float(lex.lengths.mean())
        endmark = [r["endmark"] for r in records]
        obs["register_no_end"] = h1lib.register_stats(
            [a for a, e in zip(text.lines, endmark) if not e], lex)
        obs["mean_len_by_pos"] = mean_len_by_pos(text.lines, lex)
        results["observed"][name] = obs
        log(f"{name}: observed V={obs['register']['V']:.4f} NMI={obs['register']['NMI']:.4f} "
            f"Sdep={obs['sdep']['delta']:.4f} h2={obs['h2']:.4f}")

    # ---------------- tasks --------------------------------------------------------------------
    tasks = []
    for name in ("ZL", "IT"):
        for mode in VARIANTS:
            tasks.append({"key": f"gen:{name}:{mode}", "kind": "gen", "name": name, "mode": mode,
                          "width_kind": "slots" if mode == "uni" else "chars",
                          "seed": SEED + 1, "R": R, "nperm": nperm_gen})
    if not quick:
        for name in ("ZL", "IT"):
            tasks.append({"key": f"rob:{name}:cut_glyph_width", "kind": "gen", "name": name, "mode": "cut",
                          "width_kind": "glyphs", "seed": SEED + 2, "R": R, "nperm": nperm_gen})
            tasks.append({"key": f"rob:{name}:cut_iid_widths", "kind": "gen", "name": name, "mode": "cut",
                          "width_kind": "iid", "seed": SEED + 3, "R": R, "nperm": nperm_gen})
            tasks.append({"key": f"rob:{name}:cut_register_no_end", "kind": "gen", "name": name, "mode": "cut",
                          "width_kind": "chars", "seed": SEED + 4, "R": R, "nperm": nperm_gen, "no_end": True})

    log(f"running {len(tasks)} generator tasks with {jobs} workers")
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for key, val in pool.map(worker, tasks):
            log(f"done {key}")
            kind, name, rest = key.split(":", 2)
            if kind == "gen":
                results.setdefault("generated", {}).setdefault(name, {})[rest] = val
            else:
                results.setdefault("robustness", {}).setdefault(name, {})[rest] = val

    # ---------------- validation ---------------------------------------------------------------
    results["validation"] = {}
    for name in ("ZL", "IT"):
        records, text, lex = _corpus(name)
        rng = np.random.default_rng(SEED + 5)
        big = h1lib._draw_unigram(lex, 1_000_000, rng)
        c = np.bincount(big, minlength=len(lex.types)).astype(np.float64)
        tv_big = float(0.5 * np.abs(c / c.sum() - lex.probs).sum())
        top = np.argsort(-lex.probs)[:100]
        tv_top = float(0.5 * np.abs(c[top] / c.sum() - lex.probs[top]).sum())
        # SYN-LINK positive control: with prob 0.5 the next word is drawn among types
        # whose first glyph equals the previous word's last glyph.
        by_first = {}
        for g in range(lex.k):
            idx = np.flatnonzero(lex.first == g)
            if len(idx):
                by_first[g] = (idx, np.cumsum(lex.probs[idx]) / lex.probs[idx].sum())
        rates = []
        for rep in range(10):
            rng2 = np.random.default_rng(SEED + 100 + rep)
            out = []
            for arr in text.lines:
                n = int((arr >= 0).sum())
                ws = list(h1lib._draw_unigram(lex, n, rng2))
                for j in range(1, n):
                    if rng2.random() < 0.5:
                        cand, cum = by_first.get(int(lex.last[ws[j - 1]]), (None, None))
                        if cand is not None:
                            ws[j] = int(cand[min(np.searchsorted(cum, rng2.random(), side="right"), len(cand) - 1)])
                out.append(np.array(ws, dtype=np.int64))
            rates.append(h1lib.sdep_stats(out, lex, 9, rng2)["delta"])
        results["validation"][name] = {"uni_unigram_TV_1M": tv_big,
                                       "uni_unigram_TV_1M_top100": tv_top,
                                       "syn_link_sdep": summarize(rates)}
        log(f"{name}: validation TV(1M)={tv_big:.4f} SYN-LINK Sdep={np.mean(rates):.4f}")

    with open(OUT / "results.json", "w") as fh:
        json.dump(results, fh, indent=1)
    log(f"results written in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
