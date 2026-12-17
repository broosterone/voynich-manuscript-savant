"""Q56 Part B: free paths between pages.

Pre-registered in PRE-REGISTRATION.md section 4:
  W pairs = written page boundary (last line of page i -> first line of page i+1, next line a continuation);
  I pairs = row-aligned page interleave (line j of page i -> line j of page i+1);
  score = log2 P(first unit | last unit) under M1 trained on within-line transitions;
  null  = keep the end unit, draw the start from all continuation line starts (200 draws);
  delta = observed - null mean, aggregated over pairs with a 99% bootstrap CI.
Controls: Latin wrapped to the ZL page structure (written must be positive); the same Latin written
row-major into the page slots (interleave must be positive and exceed written); shuffled pages (both ~0).
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gridlib as G

DATA = HERE.parent / "data"
N_NULL = 200


def load_pages(corpus):
    """Ordered pages with their P0 lines: list of list of dicts (line, marker, units)."""
    page_order = json.load(open(DATA / "pages.json", encoding="utf-8"))[corpus]
    bypage = defaultdict(list)
    bypage_meta = {}
    for line in open(DATA / "lines.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r["corpus"] != corpus:
            continue
        bypage[r["page"]].append(r)
    pages = []
    for pg in page_order:
        lines = sorted(bypage.get(pg, []), key=lambda r: r["line"])
        if lines:
            pages.append(lines)
    return pages


def pair_stats(pairs, model, start_pool, n_boot=1999, seed=G.SEED):
    """pairs: list of (end_unit, start_unit, optional local pool). Returns delta + CI."""
    if not pairs:
        return {"n": 0}
    rng = np.random.default_rng(seed)
    deltas = []
    for e, s, local in pairs:
        obs = model.logp(s, e)
        pool = local if local else start_pool
        draws = [model.logp(pool[rng.integers(0, len(pool))], e) for _ in range(N_NULL)]
        deltas.append(obs - float(np.mean(draws)))
    d = np.array(deltas)
    mean = float(d.mean())
    boots = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(n_boot)])
    lo, hi = np.percentile(boots, [0.5, 99.5])
    return {"n": len(d), "delta": mean, "ci_lo": float(lo), "ci_hi": float(hi)}


def collect_pairs(pages, use_markers=True):
    """W and I pairs over consecutive pages. Each page: list of dicts with marker + units."""
    W, I = [], []
    for a, b in zip(pages, pages[1:]):
        if not a or not b:
            continue
        last_a = a[-1]
        first_b = b[0]
        ok_w = (not use_markers) or (first_b["marker"] == "+" and last_a["marker"] != "=")
        if ok_w and last_a["units"] and first_b["units"]:
            W.append((last_a["units"][-1], first_b["units"][0], None))
        bmap = {r["line"]: r for r in b}
        for r in a:
            rb = bmap.get(r["line"])
            if rb is None:
                continue
            ok = (not use_markers) or (rb["marker"] == "+" and r["marker"] != "=")
            if ok and r["units"] and rb["units"]:
                I.append((r["units"][-1], rb["units"][0], None))
    return W, I


def start_pool(pages, use_markers=True):
    pool = []
    for pg in pages:
        for r in pg:
            if (not use_markers) or r["marker"] == "+":
                if r["units"]:
                    pool.append(r["units"][0])
    return pool


def local_pools(pages):
    """For each I pair, the pool of starts from the same page pair (exploratory confound check)."""
    return None


def wrap_latin_pages(zl_pages, latin_units):
    """Cut Caesar into the exact ZL page structure (line counts and line lengths)."""
    out = []
    pos = 0
    for pg in zl_pages:
        npg = []
        for r in pg:
            L = len(r["units"])
            chunk = latin_units[pos:pos + L]
            pos += L
            if len(chunk) < 2:
                chunk = []
            npg.append({"line": r["line"], "marker": "+", "units": "".join(chunk)})
        out.append(npg)
        if pos >= len(latin_units):
            break
    return out


def interleave_blocks(pages, K):
    """Write the text into the page slots row-major, so the true path is the interleave."""
    out = []
    i = 0
    while i < len(pages):
        block = pages[i:i + K]
        textlines = [r["units"] for pg in block for r in pg]
        maxl = max(len(pg) for pg in block)
        row_order = [(pi, li) for li in range(maxl) for pi in range(len(block)) if li < len(block[pi])]
        new_block = [[dict(r) for r in pg] for pg in block]
        for t, (pi, li) in enumerate(row_order):
            if t < len(textlines):
                new_block[pi][li]["units"] = textlines[t]
        out.extend(new_block)
        i += K
    return out


def main():
    res = {}
    lines = G.load_lines()
    latin = G.latin_units(DATA / "latin_pg218.txt", "U1")
    latin = G.group_units("".join(latin), "U1")

    for corpus in ("ZL", "IT"):
        pages = load_pages(corpus)
        units_all = [u for pg in pages for r in pg for u in r["units"]]
        model = G.Markov([r["units"] for pg in pages for r in pg], 1)
        pool = start_pool(pages)
        W, I = collect_pairs(pages)
        rw = pair_stats(W, model, pool)
        ri = pair_stats(I, model, pool)
        # exploratory local null for I: starts from the same page pair
        Iloc = []
        for a, b in zip(pages, pages[1:]):
            bmap = {r["line"]: r for r in b}
            local = [rb["units"][0] for rb in b if rb["marker"] == "+" and rb["units"]]
            if not local:
                continue
            for r in a:
                rb = bmap.get(r["line"])
                if rb is not None and rb["marker"] == "+" and r["marker"] != "=" and r["units"] and rb["units"]:
                    Iloc.append((r["units"][-1], rb["units"][0], local))
        ri_loc = pair_stats(Iloc, model, pool)
        res[corpus] = {"W": rw, "I": ri, "I_local_null": ri_loc,
                       "n_pages": len(pages)}
        print(corpus, "W", rw, "I", ri, "I(local null)", ri_loc)

    # ---- controls on Latin wrapped to the ZL page structure
    zl_pages = load_pages("ZL")
    latin_pages = wrap_latin_pages(zl_pages, latin)
    model = G.Markov([r["units"] for pg in latin_pages for r in pg], 1)
    pool = start_pool(latin_pages, use_markers=False)
    W, I = collect_pairs(latin_pages, use_markers=False)
    res["LATIN_written"] = {"W": pair_stats(W, model, pool), "I": pair_stats(I, model, pool)}
    print("LATIN written", res["LATIN_written"])

    interl = interleave_blocks(latin_pages, 4)
    model = G.Markov([r["units"] for pg in interl for r in pg], 1)
    pool = start_pool(interl, use_markers=False)
    W, I = collect_pairs(interl, use_markers=False)
    res["LATIN_interleaved_K4"] = {"W": pair_stats(W, model, pool), "I": pair_stats(I, model, pool)}
    print("LATIN interleaved K4", res["LATIN_interleaved_K4"])

    interl2 = interleave_blocks(latin_pages, 2)
    model = G.Markov([r["units"] for pg in interl2 for r in pg], 1)
    pool = start_pool(interl2, use_markers=False)
    W, I = collect_pairs(interl2, use_markers=False)
    res["LATIN_interleaved_K2"] = {"W": pair_stats(W, model, pool), "I": pair_stats(I, model, pool)}
    print("LATIN interleaved K2", res["LATIN_interleaved_K2"])

    rng = np.random.default_rng(G.SEED)
    shuffled = []
    for pg in latin_pages:
        shuffled.append([dict(r) for r in pg])
    allrows = [r for pg in shuffled for r in pg]
    rng.shuffle(allrows)
    k = 0
    for pg in shuffled:
        for j in range(len(pg)):
            pg[j] = allrows[k]; k += 1
    model = G.Markov([r["units"] for pg in shuffled for r in pg], 1)
    pool = start_pool(shuffled, use_markers=False)
    W, I = collect_pairs(shuffled, use_markers=False)
    res["LATIN_shuffled"] = {"W": pair_stats(W, model, pool), "I": pair_stats(I, model, pool)}
    print("LATIN shuffled", res["LATIN_shuffled"])

    json.dump(res, open(DATA / "part_b.json", "w", encoding="utf-8"), indent=1)
    print("done")


if __name__ == "__main__":
    main()
