#!/usr/bin/env python3
"""P MZ test - driver for the pre-registered protocol.

Reads read-only corpora from the project and the workspace, writes only into
wave10/p-mz-test/data/. See ../PRE-REGISTRATION.md for the fixed protocol.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import imz  # noqa: E402

PROJ = Path("/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16")
SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
ROOT = PROJ / "wave10" / "p-mz-test"
DATA = ROOT / "data"
OUT = DATA

SEED = 20261216
N_TOKENS = 10_000
MIN_FREQ = 10
SEG = 200
N_PERM = 200
N_BOOT = 1000

EVA = re.compile(r"^[a-z]+$")


# --------------------------------------------------------------------------
# Loaders (first N_TOKENS tokens in reading order, per PRE-REGISTRATION.md)
# --------------------------------------------------------------------------
def load_jsonl(path: Path, limit: int):
    toks, pages = [], []
    with open(path) as f:
        for line in f:
            rec = json.loads(line)
            for t in rec["tokens"]:
                t = t.lower()
                if EVA.fullmatch(t):
                    toks.append(t)
                    pages.append(rec["page"])
                    if len(toks) >= limit:
                        return toks, pages
    return toks, pages


def load_words(path: Path, limit: int, startswith: str | None = None,
               start_line_contains: str | None = None):
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    if startswith is not None:
        for i, l in enumerate(lines):
            if l.strip().lower().startswith(startswith):
                lines = lines[i:]
                break
    if start_line_contains is not None:
        text = "\n".join(lines)
        pos = text.find(start_line_contains)
        lines = text[pos:].splitlines()
    out = []
    for l in lines:
        for t in l.split():
            t = t.lower()
            if t.isalpha():
                out.append(t)
                if len(out) >= limit:
                    return out
    return out


def load_macer(path: Path, limit: int):
    d = json.load(open(path))
    out = []
    for v in d.values():
        for t in v:
            t = t.lower()
            if t.isalpha():
                out.append(t)
                if len(out) >= limit:
                    return out
    return out


def load_corpora():
    corpora = {}
    zl_t, zl_p = load_jsonl(PROJ / "wave1/b1-corpus/data/tokens_zl.jsonl", N_TOKENS)
    it_t, it_p = load_jsonl(PROJ / "wave1/b1-corpus/data/tokens_it.jsonl", N_TOKENS)
    corpora["ZL"] = {"tokens": zl_t, "pages": zl_p}
    corpora["IT"] = {"tokens": it_t, "pages": it_p}

    lat = load_words(PROJ / "wave2/e1-bounds/data/latin_pg218.txt", N_TOKENS, startswith="gallia est omnis")
    ita = load_words(DATA / "italian_manzoni_pg45334.txt", N_TOKENS, start_line_contains="CAPITOLO PRIMO.")
    mac = load_macer(DATA / "macer_latin_corpus.json", N_TOKENS)
    nab = load_words(PROJ / "wave1/c1-naibbe/data/naibbe_ciphertext.txt", N_TOKENS)
    corpora["LATIN"] = {"tokens": lat, "pages": None}
    corpora["ITALIAN"] = {"tokens": ita, "pages": None}
    corpora["MACER"] = {"tokens": mac, "pages": None}
    corpora["NAIBBE"] = {"tokens": nab, "pages": None}
    return corpora


# --------------------------------------------------------------------------
# Synthetic validation corpora
# --------------------------------------------------------------------------
def make_topic_text(rng: np.random.Generator, n: int = N_TOKENS, seg: int = SEG,
                    n_topics: int = 10, vocab: int = 500):
    base = 1.0 / np.arange(1, vocab + 1) ** 1.05
    base /= base.sum()
    topics = []
    for _ in range(n_topics):
        d = rng.dirichlet(np.full(vocab, 0.3))
        mix = 0.5 * base + 0.5 * d
        topics.append(mix / mix.sum())
    words = []
    for _ in range(n // seg):
        k = int(rng.integers(n_topics))
        words.extend(rng.choice(vocab, size=seg, p=topics[k]))
    return [f"w{i}" for i in words]


def make_iid_text(rng: np.random.Generator, n: int = N_TOKENS, vocab: int = 500):
    base = 1.0 / np.arange(1, vocab + 1) ** 1.05
    base /= base.sum()
    return [f"w{i}" for i in rng.choice(vocab, size=n, p=base)]


# --------------------------------------------------------------------------
# One full analysis
# --------------------------------------------------------------------------
def full_analysis(tokens, lengths, min_freq=MIN_FREQ, n_perm=N_PERM, n_boot=N_BOOT,
                  rng=None, label=""):
    t0 = time.time()
    rng = rng or np.random.default_rng(SEED)
    res = imz.analyze(tokens, lengths, min_freq)
    obs = res["summary"]["weighted_mean"]
    null = imz.permutation_null(tokens, lengths, min_freq, n_perm, rng)
    p = (1.0 + float(np.sum(null >= obs))) / (n_perm + 1.0)
    lo, hi = imz.bootstrap_ci(res["matrix"], res["vocab"], lengths, sum(lengths),
                             min_freq, n_boot, rng)
    top = sorted(res["entries"], key=lambda e: (-e["imz"], -e["freq"]))[:10]
    out = {
        "label": label,
        "n_tokens": int(sum(lengths)),
        "n_segments": len(lengths),
        "min_freq": min_freq,
        "summary": res["summary"],
        "null_mean": float(null.mean()),
        "null_sd": float(null.std()),
        "null_p2_5": float(np.percentile(null, 2.5)),
        "null_p97_5": float(np.percentile(null, 97.5)),
        "p_value": p,
        "effect": float(obs - null.mean()),
        "z": float((obs - null.mean()) / null.std()) if null.std() > 0 else 0.0,
        "ci_lo": lo,
        "ci_hi": hi,
        "top_content_words": [{"word": e["word"], "freq": e["freq"], "imz": round(e["imz"], 4)} for e in top],
        "seconds": round(time.time() - t0, 1),
    }
    print(f"[{label:22s}] I_w={obs:+.4f} null={null.mean():+.4f}+-{null.std():.4f} "
          f"p={p:.3f} CI=[{lo:+.3f},{hi:+.3f}] types={res['summary']['n_types']} ({out['seconds']}s)")
    return out


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    results = {"config": {"seed": SEED, "n_tokens": N_TOKENS, "min_freq": MIN_FREQ,
                          "segment_size": SEG, "n_perm": N_PERM, "n_boot": N_BOOT}}

    # ---------------- Validation gate ----------------
    print("== validation ==")
    lens_eq = [SEG] * 50
    v1 = {}
    for f in (10, 50):
        ex = imz.h_rand_exact(f, lens_eq, N_TOKENS)
        mc = imz.h_rand_mc(f, lens_eq, N_TOKENS, 20000, np.random.default_rng(SEED + f))
        v1[f"f{f}"] = {"exact": ex, "mc": mc, "diff": abs(ex - mc), "pass": abs(ex - mc) < 0.02}
    topic = make_topic_text(np.random.default_rng(SEED))
    v2 = full_analysis(topic, lens_eq, label="synthetic topic", n_boot=200)
    iid = make_iid_text(np.random.default_rng(SEED))
    v3 = full_analysis(iid, lens_eq, label="synthetic iid Zipf", n_boot=200)
    validation = {
        "V1_h_rand": v1,
        "V2_topic": {"pass": v2["summary"]["weighted_mean"] > 0.05 and v2["p_value"] < 0.01, **v2},
        "V3_iid": {"pass": not (v3["p_value"] < 0.01), **v3},
    }
    results["validation"] = validation
    gate_ok = all(x["pass"] for x in v1.values()) and validation["V2_topic"]["pass"] and validation["V3_iid"]["pass"]
    results["validation_gate_pass"] = bool(gate_ok)
    print("validation gate:", "PASS" if gate_ok else "FAIL")

    # ---------------- Primary ----------------
    print("== primary: N=10000, 200-token segments, min_freq=10 ==")
    corpora = load_corpora()
    lengths = [SEG] * (N_TOKENS // SEG)
    primary = {}
    for name, c in corpora.items():
        toks = c["tokens"][:N_TOKENS]
        assert len(toks) == N_TOKENS, (name, len(toks))
        primary[name] = full_analysis(toks, lengths, label=name)
        primary[name]["n_types_total"] = len(set(toks))
    results["primary"] = primary

    # corpus manifest
    manifest = {name: {"n_tokens_used": len(c["tokens"][:N_TOKENS]),
                       "n_types_total": len(set(c["tokens"][:N_TOKENS])),
                       "has_pages": c["pages"] is not None}
                for name, c in corpora.items()}
    results["manifest"] = manifest

    # ---------------- Sensitivity ----------------
    print("== sensitivity: min_freq ==")
    sens = {}
    for mf in (5, 20):
        sens[f"min_freq_{mf}"] = {}
        for name, c in corpora.items():
            toks = c["tokens"][:N_TOKENS]
            r = imz.analyze(toks, lengths, mf)
            sens[f"min_freq_{mf}"][name] = r["summary"]
            print(f"  mf={mf} {name:8s} I_w={r['summary']['weighted_mean']:+.4f}")

    print("== sensitivity: segment size ==")
    for s in (100, 500):
        key = f"seg_{s}"
        sens[key] = {}
        for name, c in corpora.items():
            toks = c["tokens"][:N_TOKENS]
            L = [s] * (N_TOKENS // s)
            r = imz.analyze(toks, L, MIN_FREQ)
            sens[key][name] = r["summary"]
            print(f"  seg={s} {name:8s} I_w={r['summary']['weighted_mean']:+.4f}")

    print("== sensitivity: page-matched segmentation ==")
    zl_page_lens = imz.page_lengths(corpora["ZL"]["pages"])
    assert sum(zl_page_lens) == N_TOKENS
    sens["page_matched"] = {"page_lengths": zl_page_lens}
    for name, c in corpora.items():
        toks = c["tokens"][:N_TOKENS]
        if name in ("ZL", "IT"):
            L = imz.page_lengths(c["pages"])
        else:
            L = imz.random_lengths_matching(zl_page_lens, np.random.default_rng(SEED))
        r = imz.analyze(toks, L, MIN_FREQ)
        sens["page_matched"][name] = {**r["summary"], "n_segments": len(L)}
        print(f"  pages {name:8s} I_w={r['summary']['weighted_mean']:+.4f} segs={len(L)}")
    results["sensitivity"] = sens

    # ---------------- Replication check (descriptive) ----------------
    print("== replication: full ZL/IT, real pages, min_freq=15, unweighted mean ==")
    rep = {}
    for name in ("ZL", "IT"):
        toks = corpora[name]["tokens"]  # only the first 10k loaded; reload full
        path = PROJ / ("wave1/b1-corpus/data/tokens_zl.jsonl" if name == "ZL" else "wave1/b1-corpus/data/tokens_it.jsonl")
        full_toks, full_pages = load_jsonl(path, 10**9)
        L = imz.page_lengths(full_pages)
        r = imz.analyze(full_toks, L, 15)
        rep[name] = {**r["summary"], "n_segments": len(L), "n_tokens": len(full_toks)}
        print(f"  {name}: mean={r['summary']['mean']:+.4f} weighted={r['summary']['weighted_mean']:+.4f} tokens={len(full_toks)}")
    results["replication"] = rep

    with open(OUT / "results.json", "w") as f:
        json.dump(results, f, indent=1)

    # CSV of the primary table
    with open(OUT / "results_primary.csv", "w") as f:
        f.write("corpus,n_tokens,n_types_total,n_types_min10,I_weighted,I_mean,median,p90,frac_ge_0.5,"
                "null_mean,null_sd,p_value,effect,z,ci_lo,ci_hi\n")
        for name, r in primary.items():
            s = r["summary"]
            f.write(f"{name},{r['n_tokens']},{r['n_types_total']},{s['n_types']},"
                    f"{s['weighted_mean']:.6f},{s['mean']:.6f},{s['median']:.6f},{s['p90']:.6f},"
                    f"{s['frac_ge_0_5']:.4f},{r['null_mean']:.6f},{r['null_sd']:.6f},"
                    f"{r['p_value']:.4f},{r['effect']:.6f},{r['z']:.3f},{r['ci_lo']:.6f},{r['ci_hi']:.6f}\n")
    print("wrote", OUT / "results.json", "and", OUT / "results_primary.csv")


if __name__ == "__main__":
    main()
