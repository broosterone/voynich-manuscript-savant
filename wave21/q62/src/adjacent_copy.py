#!/usr/bin/env python3
"""Q62 Part II: gestures on the ZL lexicon and their tradeoffs.

IIa: adjacent-copy gesture (copy previous word with edits).
IIb: boundary-agreement gesture (first glyph conditioned on previous last glyph).
Reuses the H1 line-filling machinery (read-only import from wave8/h1-line-filling/src).
Writes data/adjacent_copy.json.
"""
import json, os, sys, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
H1 = os.path.join(ROOT, "wave8", "h1-line-filling", "src")
sys.path.insert(0, H1)
import vstats  # noqa: E402
import h1lib  # noqa: E402

ZL = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt"
P_GRID = [0.0, 0.02, 0.05, 0.08, 0.12, 0.20, 0.40]
Q_GRID = [0.0, 0.1, 0.25, 0.5, 1.0]
SEEDS = [20261217 + r for r in range(5)]
E_SUB, E_INS, E_DEL = 0.2, 0.05, 0.05
N_PERM = 999


def load_pages(path, name="ZL"):
    parsed = h1lib.parse_file(path, name)
    pages = []
    for page in parsed["page_order"]:
        lines = []
        for lineno in sorted(parsed["pages"][page]["lines"]):
            rec = parsed["pages"][page]["lines"][lineno]
            if not h1lib.is_prose(rec["meta"]):
                continue
            toks = [t.lower() for t in rec["tokens"]]
            if toks:
                lines.append(toks)
        if lines:
            pages.append(lines)
    return pages


def s_dep(lines, n_perm=N_PERM, seed=1):
    rng = np.random.default_rng(seed)
    first, last = [], []
    for ln in lines:
        for w in ln:
            gs = vstats.split_glyphs(w)
            first.append(gs[0]); last.append(gs[-1])
    pi, pj, groups = vstats.boundary_pairs(lines)
    li, fi, k = vstats.encode_shared([last[i] for i in pi], [first[j] for j in pj])
    res = vstats.delta_mi(li, fi, k, n_perm, rng, groups=groups)
    return res["delta"]


def register_v(lines):
    tab = np.zeros((len(h1lib.SUFFIX_NAMES), len(h1lib.POSITIONS)), dtype=np.int64)
    for ln in lines:
        n = len(ln)
        if n < 5:
            continue
        for i, w in enumerate(ln):
            tab[h1lib.SUFFIX_NAMES.index(h1lib.suffix_class(w)), h1lib.PIDX[h1lib.position_class(i, n)]] += 1
    return h1lib.table_stats(tab)["V"]


def repetition_ratio(pages, n_shuffle=30, seed=1):
    rng = np.random.default_rng(seed)
    def obs(pgs):
        pairs = [(a, b) for p in pgs for ln in p for a, b in zip(ln, ln[1:])]
        return sum(a == b for a, b in pairs), len(pairs)
    o, n = obs(pages)
    null = []
    for _ in range(n_shuffle):
        shuffled = []
        for p in pages:
            words = [w for ln in p for w in ln]
            rng.shuffle(words)
            it = iter(words)
            shuffled.append([[next(it) for _ in ln] for ln in p])
        oo, nn = obs(shuffled)
        null.append(oo / nn)
    return (o / n) / (sum(null) / len(null))


def basic(lines, vocab=None):
    words = [w for ln in lines for w in ln]
    c = collections.Counter(words)
    types = len(c)
    hapax = sum(1 for v in c.values() if v == 1) / types
    out = {"words": len(words), "types": types, "ttr": len(words) / types,
           "hapax": hapax, "mean_len": sum(map(len, words)) / len(words)}
    if vocab is not None:
        out["existing_share"] = sum(w in vocab for w in words) / len(words)
    return out


def generate_copy(lex, slots, p, rng, alphabet):
    out = []
    for n in slots:
        ln = []
        for i in range(n):
            if i == 0 or rng.random() >= p:
                t = int(np.searchsorted(lex.cum, rng.random(), side="right"))
                t = min(t, len(lex.types) - 1)
                ln.append(lex.types[t])
            else:
                prev = ln[-1]
                gs = list(vstats.split_glyphs(prev))
                new = []
                for g in gs:
                    if rng.random() < E_DEL:
                        continue
                    new.append(alphabet[rng.integers(len(alphabet))] if rng.random() < E_SUB else g)
                    if rng.random() < E_INS:
                        new.append(alphabet[rng.integers(len(alphabet))])
                ln.append("".join(new) if new else prev)
        out.append(ln)
    return out


def build_transition(lines, alphabet):
    counts = {g: {h: 0.5 for h in alphabet} for g in alphabet}
    for ln in lines:
        for a, b in zip(ln, ln[1:]):
            gl = vstats.split_glyphs(a)[-1]
            fg = vstats.split_glyphs(b)[0]
            if gl in counts and fg in counts[gl]:
                counts[gl][fg] += 1
    return {g: np.cumsum([counts[g][h] for h in alphabet]) / sum(counts[g].values()) for g in alphabet}


def generate_agree(lex, slots, q, rng, alphabet, trans):
    out = []
    for n in slots:
        ln = []
        for i in range(n):
            t = int(np.searchsorted(lex.cum, rng.random(), side="right"))
            t = min(t, len(lex.types) - 1)
            w = lex.types[t]
            if i > 0 and rng.random() < q:
                pl = vstats.split_glyphs(ln[-1])[-1]
                cum = trans.get(pl)
                if cum is not None:
                    g = alphabet[min(int(np.searchsorted(cum, rng.random(), side="right")), len(alphabet) - 1)]
                    w = g + "".join(vstats.split_glyphs(w)[1:])
            ln.append(w)
        out.append(ln)
    return out


def run_grid(name, params, gen, lex, slots, alphabet, vocab):
    grid = {}
    for p in params:
        runs = []
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            gen_lines_ = gen(p, rng)
            m = {"s_dep": s_dep(gen_lines_), "register_v": register_v(gen_lines_),
                 "repetition": repetition_ratio(gen_lines_)}
            m.update(basic(gen_lines_, vocab))
            runs.append(m)
        agg = {k: {"mean": float(np.mean([r[k] for r in runs])),
                   "sd": float(np.std([r[k] for r in runs], ddof=1)),
                   "min": float(np.min([r[k] for r in runs])),
                   "max": float(np.max([r[k] for r in runs]))} for k in runs[0]}
        grid[str(p)] = {"runs": runs, "agg": agg}
        print(f"{name} p={p:4.2f}  S_dep {agg['s_dep']['mean']:+.4f} [{agg['s_dep']['min']:+.4f},{agg['s_dep']['max']:+.4f}]  "
              f"hapax {agg['hapax']['mean']:.4f}  TTR {agg['ttr']['mean']:.3f}  "
              f"repet {agg['repetition']['mean']:.3f}  V {agg['register_v']['mean']:.4f}  "
              f"exist {agg.get('existing_share', {}).get('mean', float('nan')):.3f}", flush=True)
    return grid


def main():
    pages = load_pages(ZL)
    lines = [ln for pgs in pages for ln in pgs]
    slots = [len(ln) for ln in lines]
    text = h1lib.Text.observed([{"tokens": ln} for ln in lines])
    lex = h1lib.Lexicon(text)
    vocab = set(lex.types)
    alphabet = sorted({g for w in lex.types for g in vstats.split_glyphs(w)})
    trans = build_transition(lines, alphabet)

    ref = {"s_dep": s_dep(lines), "register_v": register_v(lines), "repetition": repetition_ratio(pages)}
    ref.update(basic(lines, vocab))
    print("ZL reference:", {k: round(v, 4) for k, v in ref.items()}, flush=True)

    copy_grid = run_grid("copy", P_GRID, lambda p, rng: generate_copy(lex, slots, p, rng, alphabet),
                         lex, slots, alphabet, vocab)
    agree_grid = run_grid("agree", Q_GRID, lambda q, rng: generate_agree(lex, slots, q, rng, alphabet, trans),
                          lex, slots, alphabet, vocab)

    def mean_at(grid, p, k):
        return grid[str(p)]["agg"][k]["mean"]
    checks = {}
    checks["copy"] = {
        "P8_control_zero": -0.01 <= mean_at(copy_grid, 0.0, "s_dep") <= 0.01,
        "P8_effect_04": mean_at(copy_grid, 0.4, "s_dep") >= 0.3,
        "P9_closable_le_012": any(mean_at(copy_grid, p, "s_dep") >= 0.17 for p in P_GRID if p <= 0.12),
        "P11_no_joint_solution": not any(0.17 <= mean_at(copy_grid, p, "s_dep") <= 0.19
                                         and mean_at(copy_grid, p, "hapax") >= 0.66
                                         and mean_at(copy_grid, p, "ttr") <= 4.89
                                         and mean_at(copy_grid, p, "repetition") <= 1.62 for p in P_GRID),
    }
    ps = [p for p in P_GRID if mean_at(copy_grid, p, "s_dep") >= 0.17]
    p_star = min(ps) if ps else None
    checks["copy"]["p_star"] = p_star
    if p_star is not None:
        checks["copy"].update({
            "P10_hapax_le_060": mean_at(copy_grid, p_star, "hapax") <= 0.60,
            "P10_ttr_ge_510": mean_at(copy_grid, p_star, "ttr") >= 5.10,
            "P10_register_le_005": mean_at(copy_grid, p_star, "register_v") <= 0.05,
            "P10_repet_ge_162": mean_at(copy_grid, p_star, "repetition") >= 1.62,
        })
    qs = [q for q in Q_GRID if mean_at(agree_grid, q, "s_dep") >= 0.17]
    q_star = min(qs) if qs else None
    checks["agree"] = {
        "P12_control_zero": -0.01 <= mean_at(agree_grid, 0.0, "s_dep") <= 0.01,
        "P12_effect_q1": mean_at(agree_grid, 1.0, "s_dep") >= 0.12,
        "P14_ttr_le_460_q1": mean_at(agree_grid, 1.0, "ttr") <= 4.60,
        "P14_existing_lt_075_q1": mean_at(agree_grid, 1.0, "existing_share") < 0.75,
        "P15_no_joint_solution": not any(0.17 <= mean_at(agree_grid, q, "s_dep") <= 0.19
                                         and mean_at(agree_grid, q, "hapax") <= 0.72
                                         and mean_at(agree_grid, q, "ttr") >= 4.69 for q in Q_GRID),
        "q_star": q_star,
    }
    sds = [mean_at(agree_grid, q, "s_dep") for q in Q_GRID]
    ranks = np.argsort(np.argsort(sds))
    rho = float(np.corrcoef(ranks, np.arange(len(sds)))[0, 1])
    checks["agree"]["P13_spearman"] = rho
    checks["agree"]["P13_confirmed"] = rho >= 0.8

    print("checks:", json.dumps(checks, indent=1), flush=True)
    json.dump({"reference_ZL": ref, "copy_grid": copy_grid, "agree_grid": agree_grid,
               "checks": checks,
               "design": {"p_grid": P_GRID, "q_grid": Q_GRID, "seeds": SEEDS,
                          "e_sub": E_SUB, "e_ins": E_INS, "e_del": E_DEL, "n_perm": N_PERM}},
              open(os.path.join(DATA, "adjacent_copy.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
