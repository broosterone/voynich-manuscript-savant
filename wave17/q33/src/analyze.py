"""Q33 analysis: line ends and the prediction of ambiguous signs.

Implements the pre-registered tests C1-C4 of PRE-REGISTRATION.md on ZL (primary)
and IT (replication), plus descriptive replications of B6.
"""
import difflib
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SEED = 20261217
NPERM = 999
CLEAN_RE = re.compile(r"^[a-z]{1,20}$")
SUFFIXES = ["edy", "dy", "aiin", "ey", "ol", "ar", "al", "or", "in"]
ORDER = sorted(SUFFIXES, key=len, reverse=True)
CLASSES = SUFFIXES + ["other"]
POSITIONS = ["first", "second", "middle", "penultimate", "last"]


def is_clean(w):
    return CLEAN_RE.match(w) is not None


def suffix_class(word):
    for s in ORDER:
        if word.endswith(s):
            return s
    return "other"


def position_class(i, n):
    if i == 0:
        return "first"
    if i == 1:
        return "second"
    if i == n - 1:
        return "last"
    if i == n - 2:
        return "penultimate"
    return "middle"


def load(name):
    with open(DATA / f"lines_{name.lower()}.jsonl", encoding="utf-8") as fh:
        return [json.loads(l) for l in fh]


def cramer_v(table):
    t = np.asarray(table, dtype=float)
    t = t[t.sum(1) > 0][:, t.sum(0) > 0]
    if t.shape[0] < 2 or t.shape[1] < 2:
        return float("nan")
    n = t.sum()
    exp = t.sum(1, keepdims=True) @ t.sum(0, keepdims=True) / n
    chi2 = float(((t - exp) ** 2 / exp).sum())
    return math.sqrt(chi2 / (n * min(t.shape[0] - 1, t.shape[1] - 1)))


def nmi(table):
    t = np.asarray(table, dtype=float)
    n = t.sum()
    p = t / n
    pr = p.sum(1, keepdims=True)
    pc = p.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(p > 0, p * np.log2(p / (pr @ pc)), 0.0)
    h = float(-(np.where(pr > 0, pr * np.log2(pr), 0.0)).sum())
    return float(terms.sum()) / h if h > 0 else float("nan")


def odds_ratio(table, col_a, col_b, row):
    """OR for class row, col_a vs col_b, rest as reference; +0.5 correction."""
    t = np.asarray(table, dtype=float) + 0.5
    a = t[row, col_a]
    b = t[row, col_b]
    ra = t[:, col_a].sum() - a
    rb = t[:, col_b].sum() - b
    return float((a / b) / (ra / rb))


# ---------------------------------------------------------------- descriptive

def b6_replication(lines):
    counts = np.zeros((len(CLASSES), len(POSITIONS)), dtype=np.int64)
    for rec in lines:
        toks = rec["tokens"]
        n = len(toks)
        if n < 5:
            continue
        for i, w in enumerate(toks):
            if is_clean(w):
                counts[CLASSES.index(suffix_class(w)), POSITIONS.index(position_class(i, n))] += 1
    t_last = counts[:, 4]
    t_mid = counts[:, 2]
    two = np.column_stack([t_last, t_mid])
    return {
        "V_10x5": cramer_v(counts),
        "NMI_10x5": nmi(counts),
        "V_last_vs_middle": cramer_v(two),
        "counts": counts.tolist(),
        "am_last": int(counts[CLASSES.index("other"), 4]) if False else int(sum(
            1 for rec in lines for i, w in enumerate(rec["tokens"])
            if len(rec["tokens"]) >= 5 and is_clean(w) and w.endswith("am") and i == len(rec["tokens"]) - 1)),
        "am_total": int(sum(1 for rec in lines for w in rec["tokens"] if is_clean(w) and w.endswith("am"))),
    }


def word_length_profile(lines):
    last, mid = [], []
    for rec in lines:
        toks = rec["tokens"]
        n = len(toks)
        if n < 5:
            continue
        for i, w in enumerate(toks):
            if is_clean(w):
                (last if i == n - 1 else mid).append(len(w)) if i == n - 1 or position_class(i, n) == "middle" else None
    return {"mean_last": float(np.mean(last)), "mean_middle": float(np.mean(mid)),
            "n_last": len(last), "n_middle": len(mid)}


# ---------------------------------------------------------------- C1

def c1_am(lines):
    """Dedicated am vs rest table for the C1 classification (am is the target)."""
    table = np.zeros((2, 3), dtype=np.int64)  # am/rest x pf_last, nonpf_last, middle
    for rec in lines:
        toks = rec["tokens"]
        n = len(toks)
        if n < 5 or not rec.get("in_span", True):
            continue
        for i, w in enumerate(toks):
            if not is_clean(w):
                continue
            pos = position_class(i, n)
            if pos == "last":
                col = 0 if rec["para_final"] else 1
            elif pos == "middle":
                col = 2
            else:
                continue
            table[0 if w.endswith("am") else 1, col] += 1
    # 10-class version for V_excl
    ten = np.zeros((len(CLASSES), 2), dtype=np.int64)
    for rec in lines:
        toks = rec["tokens"]
        n = len(toks)
        if n < 5 or rec["para_final"] or not rec.get("in_span", True):
            continue
        for i, w in enumerate(toks):
            if not is_clean(w):
                continue
            pos = position_class(i, n)
            if pos == "last":
                ten[CLASSES.index(suffix_class(w)), 0] += 1
            elif pos == "middle":
                ten[CLASSES.index(suffix_class(w)), 1] += 1
    return {
        "table_am": table.tolist(),
        "OR_am_excl": odds_ratio(table, 1, 2, 0),
        "OR_am_pf": odds_ratio(table, 0, 1, 0),
        "V_excl": cramer_v(ten),
        "ten_counts": ten.tolist(),
    }


def classify_c1(r):
    if r["V_excl"] >= 0.15 and r["OR_am_excl"] >= 2.0:
        return "line-end"
    if r["OR_am_pf"] >= 2.0 and r["V_excl"] < 0.15:
        return "paragraph-end"
    return "mixed"


# ---------------------------------------------------------------- C2

def c2(lines):
    am_pos = []  # (is_last, type)
    for rec in lines:
        toks = rec["tokens"]
        n = len(toks)
        for i, w in enumerate(toks):
            if is_clean(w) and w.endswith("am"):
                am_pos.append((i == n - 1, w))
    if not am_pos:
        return None
    is_last = np.array([p for p, _ in am_pos])
    types = [w for _, w in am_pos]

    def f_stat(assign):
        last_types = [assign[k] for k in range(len(assign)) if is_last[k]]
        inner = set(assign[k] for k in range(len(assign)) if not is_last[k])
        if not last_types:
            return float("nan")
        return sum(1 for t in last_types if t in inner) / len(last_types)

    f_obs = f_stat(types)
    rng = random.Random(SEED)
    null = np.empty(NPERM)
    work = list(types)
    for r in range(NPERM):
        rng.shuffle(work)
        null[r] = f_stat(work)
    p_low = float((1 + np.sum(null <= f_obs)) / (NPERM + 1))
    return {"n_am": len(types), "n_last": int(is_last.sum()), "f_obs": f_obs,
            "null_mean": float(null.mean()), "null_p01": float(np.quantile(null, 0.01)),
            "p_low": p_low,
            "verdict": "distinct inventory" if (f_obs <= 0.80 and p_low <= 0.01) else "shared inventory",
            "top_last": Counter(t for t, l in zip(types, is_last) if l).most_common(12),
            "top_inner": Counter(t for t, l in zip(types, is_last) if not l).most_common(12)}


# ---------------------------------------------------------------- C3

def prefix_set(types):
    ps = set()
    for v in types:
        for L in range(1, len(v)):
            ps.add(v[:L])
    return ps


def c3(lines, name):
    types = set(w for rec in lines for w in rec["tokens"] if is_clean(w))
    ps = prefix_set(types)
    lens = sorted(set(len(w) for w in types))

    def tables(lines_):
        last = defaultdict(lambda: [0, 0])  # L -> [n, n_prefix]
        mid = defaultdict(lambda: [0, 0])
        for rec in lines_:
            toks = rec["tokens"]
            n = len(toks)
            if n < 5:
                continue
            for i, w in enumerate(toks):
                if not is_clean(w):
                    continue
                pos = position_class(i, n)
                if pos == "last":
                    last[len(w)][0] += 1
                    last[len(w)][1] += int(w in ps)
                elif pos == "middle":
                    mid[len(w)][0] += 1
                    mid[len(w)][1] += int(w in ps)
        return dict(last), dict(mid)

    last, mid = tables(lines)

    def d_stat(last, mid):
        num = den = 0.0
        for L in lens:
            if last.get(L, [0, 0])[0] >= 10 and mid.get(L, [0, 0])[0] >= 20:
                rl = last[L][1] / last[L][0]
                rm = mid[L][1] / mid[L][0]
                wgt = last[L][0]
                num += wgt * (rl - rm)
                den += wgt
        return num / den if den else float("nan")

    d_obs = d_stat(last, mid)
    rng = random.Random(SEED + 1)
    null = np.empty(NPERM)
    toks_list = [list(rec["tokens"]) for rec in lines if len(rec["tokens"]) >= 5]
    for r in range(NPERM):
        shuf = []
        for toks in toks_list:
            t = list(toks)
            rng.shuffle(t)
            shuf.append({"tokens": t})
        l2, m2 = tables(shuf)
        null[r] = d_stat(l2, m2)
    p_up = float((1 + np.sum(null >= d_obs)) / (NPERM + 1))
    return {"D": d_obs, "null_mean": float(null.mean()), "null_p99": float(np.quantile(null, 0.99)),
            "p_upper": p_up, "rate_last": {L: last[L] for L in sorted(last)},
            "rate_mid": {L: mid[L] for L in sorted(mid)},
            "verdict": "line ends are truncated" if (d_obs >= 0.05 and p_up <= 0.01) else "not truncated"}


# ---------------------------------------------------------------- C4

def levenshtein(a, b):
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def c4(zl, it):
    zmap = {(r["page"], r["line"]): r["tokens"] for r in zl}
    imap = {(r["page"], r["line"]): r["tokens"] for r in it}
    pairs = []
    for key in sorted(set(zmap) & set(imap)):
        z, i = zmap[key], imap[key]
        if len(z) < 3 or len(i) < 3:
            continue
        sm = difflib.SequenceMatcher(None, z, i, autojunk=False)
        plist = []  # (label, sim, exact, len_i - len_z)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                for k in range(i2 - i1):
                    plist.append(("pair", i1 + k, j1 + k, 1.0, 1))
            elif tag == "replace":
                for k in range(min(i2 - i1, j2 - j1)):
                    a, b = z[i1 + k], i[j1 + k]
                    sim = 1 - levenshtein(a, b) / max(len(a), len(b))
                    plist.append(("pair", i1 + k, j1 + k, sim, int(a == b)))
        for kind, zi, ji, sim, ex in plist:
            if zi == len(z) - 1 or ji == len(i) - 1:
                lab = "last"
            elif 1 <= zi <= len(z) - 2 and 1 <= ji <= len(i) - 2:
                lab = "middle"
            else:
                lab = "first"
            pairs.append((key, lab, sim, ex, len(i[ji]) - len(z[zi])))
    last = [p for p in pairs if p[1] == "last"]
    mid = [p for p in pairs if p[1] == "middle"]
    d_obs = float(np.mean([p[2] for p in last]) - np.mean([p[2] for p in mid]))
    by_line = defaultdict(list)
    for p in pairs:
        if p[1] in ("last", "middle"):
            by_line[p[0]].append(p)
    rng = random.Random(SEED + 2)
    null = np.empty(NPERM)
    for r in range(NPERM):
        sl, sm_ = [], []
        for key, ps in by_line.items():
            labs = [p[1] for p in ps]
            rng.shuffle(labs)
            for p, lab in zip(ps, labs):
                (sl if lab == "last" else sm_).append(p[2])
        null[r] = float(np.mean(sl) - np.mean(sm_))
    p_low = float((1 + np.sum(null <= d_obs)) / (NPERM + 1))
    return {"n_last": len(last), "n_middle": len(mid),
            "sim_last": float(np.mean([p[2] for p in last])),
            "sim_middle": float(np.mean([p[2] for p in mid])),
            "exact_last": float(np.mean([p[3] for p in last])),
            "exact_middle": float(np.mean([p[3] for p in mid])),
            "len_diff_last": float(np.mean([p[4] for p in last])),
            "len_diff_middle": float(np.mean([p[4] for p in mid])),
            "D": d_obs, "null_mean": float(null.mean()),
            "null_p01": float(np.quantile(null, 0.01)), "p_lower": p_low,
            "verdict": "line-end ambiguity" if (d_obs <= -0.05 and p_low <= 0.01) else "no line-end-specific ambiguity"}


# ---------------------------------------------------------------- main

def main():
    out = {}
    corpora = {name: load(name) for name in ("ZL", "IT")}
    for name, lines in corpora.items():
        res = {}
        res["b6"] = b6_replication(lines)
        res["length"] = word_length_profile(lines)
        res["c1"] = c1_am(lines)
        res["c1_verdict"] = classify_c1(res["c1"])
        res["c2"] = c2(lines)
        res["c3"] = c3(lines, name)
        out[name] = res
    out["c4"] = c4(corpora["ZL"], corpora["IT"])
    with open(DATA / "results.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, default=str)
    print(json.dumps({
        n: {"b6_V": out[n]["b6"]["V_10x5"], "b6_NMI": out[n]["b6"]["NMI_10x5"],
            "V_last_mid": out[n]["b6"]["V_last_vs_middle"],
            "am_last": out[n]["b6"]["am_last"], "am_total": out[n]["b6"]["am_total"],
            "c1": {k: out[n]["c1"][k] for k in ("V_excl", "OR_am_excl", "OR_am_pf")},
            "c1_verdict": out[n]["c1_verdict"],
            "c2": {k: out[n]["c2"][k] for k in ("f_obs", "null_mean", "p_low", "verdict")},
            "c3": {k: out[n]["c3"][k] for k in ("D", "null_mean", "p_upper", "verdict")},
            "len": out[n]["length"]}
        for n in ("ZL", "IT")} | {"c4": {k: out["c4"][k] for k in
            ("sim_last", "sim_middle", "D", "p_lower", "verdict", "len_diff_last", "len_diff_middle")}},
        indent=2))


if __name__ == "__main__":
    main()
