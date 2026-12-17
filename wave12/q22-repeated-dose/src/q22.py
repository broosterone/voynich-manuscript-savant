#!/usr/bin/env python3
"""Q22 repeated dose - pre-registered analysis (see PRE-REGISTRATION.md).

Pipeline:
  1. Parse IVTFF into preparations (paragraphs) made of runs of readable tokens.
  2. Build unit occurrences (exact token or stem) and their left/right contexts.
  3. Endpoints E1-E3: T = mean_w [ div_R(w) - div_L(w) ].
  4. Within-run permutation null (2000 draws), section contrasts, positional
     profile, and implant power arms.

Usage: python3 -B src/q22.py [stage]
  stage = main | sections | power | all   (default all)
"""
import sys, re, json, random, statistics, csv, math
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
COMMENT = re.compile(r"<!.*?;>")
LOCUS = re.compile(r"^<([^>]+)>\s*(.*)$")
UNCERTAIN = set("?[]{}()!'\"")
SEED_MAIN = 220141
SEED_POWER = 220142
SEED_SECTIONS = 220143
B_PERM = 2000
B_SECTIONS = 500

SECTIONS = [
    ("herbal", 1, 66), ("astronomical", 67, 73), ("balneological", 75, 84),
    ("cosmological", 85, 86), ("zodiac", 87, 102), ("pharma", 103, 116),
]

def folio_num(page):
    m = re.match(r"f(\d+)", page)
    return int(m.group(1)) if m else None

def section_of(page):
    n = folio_num(page)
    if n is None:
        return "other"
    for name, a, b in SECTIONS:
        if a <= n <= b:
            return name
    return "other"

# ---------------------------------------------------------------- parsing
def parse_runs(path, comma_barrier=False):
    """Return preparations: list of {page, runs} with runs of readable tokens."""
    paras = []
    cur = None
    run = []

    def close_run():
        nonlocal run
        if run and cur is not None:
            cur["runs"].append(run)
        run = []

    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = COMMENT.sub("", raw)
        m = LOCUS.match(line.strip())
        if not m:
            continue
        loc, text = m.group(1), m.group(2)
        page = loc.split(".")[0]
        for piece in re.split(r"([.,])", text):
            piece = piece.strip()
            if not piece:
                continue
            if piece in ".,":
                if piece == "," and comma_barrier:
                    close_run()
                continue
            opened = "<%>" in piece
            closed = "<$>" in piece
            body = piece.replace("<%>", "").replace("<$>", "").strip()
            if opened:
                close_run()
                cur = {"page": page, "runs": []}
                paras.append(cur)
            if cur is None:
                continue
            readable = (body and not any(c in body for c in UNCERTAIN)
                        and not body.startswith("@") and not body.startswith("&"))
            if readable:
                run.append(body)
            else:
                close_run()
            if closed:
                close_run()
                cur = None
    close_run()
    return [p for p in paras if p["runs"]]

def load_section(path, sec, comma_barrier=False):
    return [p for p in parse_runs(path, comma_barrier) if section_of(p["page"]) == sec]

# ---------------------------------------------------------------- units
def unit_of(tok, mode):
    if mode == "stem":
        return re.sub(r"[il]+$", "", tok)
    return tok

def make_corpus(paras, mode):
    """List of paragraphs; each paragraph is a list of runs of (unit, token)."""
    out = []
    for p in paras:
        out.append([[(unit_of(t, mode), t) for t in run] for run in p["runs"]])
    return out

def eligible_units(corpus, k):
    """Invariant eligibility: a paragraph instance with >=k occurrences and
    >=4 total occurrences."""
    counts = []
    total = Counter()
    for para in corpus:
        c = Counter()
        for run in para:
            for u, _ in run:
                c[u] += 1
        for u, v in c.items():
            total[u] += v
        counts.append(c)
    U = set()
    for u, tot in total.items():
        if tot < 4:
            continue
        if max((c[u] for c in counts), default=0) >= k:
            U.add(u)
    return U

def neigh(tok, gran):
    if gran == 0:
        return tok
    if gran == 1:
        return tok[-1]
    return tok[-2:] if len(tok) >= 2 else tok

def contexts(corpus, U):
    ctx = defaultdict(list)
    for para in corpus:
        for run in para:
            n = len(run)
            for i in range(1, n - 1):
                u = run[i][0]
                if u in U:
                    ctx[u].append((run[i - 1][1], run[i + 1][1]))
    return ctx

def stat_from_ctx(ctx, U, gran, min_m=3):
    vals = []
    for u in U:
        lst = ctx.get(u)
        if not lst:
            continue
        m = len(lst)
        if m < min_m:
            continue
        L = {neigh(l, gran) for l, _ in lst}
        R = {neigh(r, gran) for _, r in lst}
        vals.append((len(R) - len(L)) / m)
    if not vals:
        return 0.0, 0
    return statistics.mean(vals), len(vals)

def permute_and_stat(corpus, U, rng, B, grans=(0, 1, 2)):
    """Within-run permutation null for the requested granularities."""
    out = {g: [] for g in grans}
    for _ in range(B):
        ctx = defaultdict(list)
        for para in corpus:
            for run in para:
                items = run[:]
                rng.shuffle(items)
                n = len(items)
                for i in range(1, n - 1):
                    u = items[i][0]
                    if u in U:
                        ctx[u].append((items[i - 1][1], items[i + 1][1]))
        for g in grans:
            out[g].append(stat_from_ctx(ctx, U, g)[0])
    return out

def pval(obs, null):
    return (1 + sum(1 for x in null if x >= obs)) / (len(null) + 1)

def quantile(xs, q):
    ys = sorted(xs)
    idx = min(len(ys) - 1, max(0, int(math.ceil(q * len(ys))) - 1))
    return ys[idx]

def mean_sd(xs):
    return statistics.mean(xs), statistics.pstdev(xs)

# ---------------------------------------------------------------- stages
def run_pipeline(paras, k, mode, B, seed, grans=(0, 1, 2), keep_null=False):
    corpus = make_corpus(paras, mode)
    U = eligible_units(corpus, k)
    ctx = contexts(corpus, U)
    obs = {}
    for g in grans:
        t, n = stat_from_ctx(ctx, U, g)
        obs[g] = {"T": t, "n_units": n}
    rng = random.Random(seed)
    null = permute_and_stat(corpus, U, rng, B, grans)
    res = {"k": k, "mode": mode, "B": B, "n_units_universe": len(U),
           "n_paragraphs": len(paras), "endpoints": {}}
    for g in grans:
        ns = null[g]
        mu, sd = mean_sd(ns)
        p = pval(obs[g]["T"], ns)
        res["endpoints"][f"E{g+1}"] = {
            "T": obs[g]["T"], "n_units": obs[g]["n_units"], "p_one_sided": p,
            "null_mean": mu, "null_sd": sd,
            "null_q9833": quantile(ns, 0.98333), "null_q975": quantile(ns, 0.975),
        }
        if keep_null:
            res.setdefault("null_draws", {})[f"E{g+1}"] = ns
    return res

def fmt_res(label, res):
    lines = [f"== {label}: paras={res['n_paragraphs']} units={res['n_units_universe']} k={res['k']} mode={res['mode']} B={res['B']}"]
    for e, d in res["endpoints"].items():
        lines.append(f"  {e}: T={d['T']:+.5f} n={d['n_units']} p={d['p_one_sided']:.4f} "
                     f"null {d['null_mean']:+.5f} +- {d['null_sd']:.5f} (q98.33={d['null_q9833']:+.5f})")
    return "\n".join(lines)

def positional_profile(paras):
    first = last = 0.0
    n_inst = 0
    rows = []
    for p in paras:
        flat = [t for run in p["runs"] for t in run]
        n = len(flat)
        c = Counter(flat)
        for w, k in c.items():
            if k < 3:
                continue
            pos = [i for i, x in enumerate(flat) if x == w]
            n_inst += 1
            first += k / n
            last += k / n
            rows.append((p["page"], w, k, n, pos[0], pos[-1]))
    obs_first = sum(1 for r in rows if r[4] == 0)
    obs_last = sum(1 for r in rows if r[5] == r[3] - 1)
    return {"instances": n_inst, "exp_first": first, "obs_first": obs_first,
            "exp_last": last, "obs_last": obs_last, "rows": rows}

def implant(corpus, U, rng, q, frac, null_implant=False):
    chosen = set(rng.sample(sorted(U), min(20, len(U))))
    out = [[run[:] for run in para] for para in corpus]
    qi = 0
    for para in out:
        for run in para:
            n = len(run)
            targets = []
            for i in range(1, n - 1):
                if run[i][0] in chosen and rng.random() < frac:
                    targets.append(i)
            for i in targets:
                if null_implant:
                    cand = [t for j, (u, t) in enumerate(run) if j != i]
                    if cand:
                        run[i - 1] = (run[i - 1][0], rng.choice(cand))
                else:
                    qt = f"Q{qi % q + 1}"
                    qi += 1
                    run[i - 1] = (qt, qt)
    return out

def stage_power(corpus, U, null_mu, null_sd, n_trials=100):
    arms = {"A_strong_q3": (3, 1.0, False), "B_weak_q3": (3, 0.3, False),
            "C_diluted_q6": (6, 1.0, False), "D_null_implant": (3, 1.0, True)}
    rng = random.Random(SEED_POWER)
    thr = null_mu + 2.13 * null_sd
    out = {}
    for name, (q, frac, nullimp) in arms.items():
        ts = []
        for _ in range(n_trials):
            c2 = implant(corpus, U, rng, q, frac, nullimp)
            ctx = contexts(c2, U)
            t, _ = stat_from_ctx(ctx, U, 0)
            ts.append(t)
        det = sum(1 for t in ts if t > thr)
        out[name] = {"trials": n_trials, "detected": det, "threshold": thr,
                     "mean_T": statistics.mean(ts), "sd_T": statistics.pstdev(ts)}
    return out

def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

def main(stage="all"):
    results = {}
    t0 = __import__("time").time()
    if stage in ("main", "all"):
        for ed, fname in [("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"), ("GC", "GC2a-n.txt")]:
            paras = load_section(SHARED / fname, "pharma")
            keep = ed == "ZL"
            res = run_pipeline(paras, k=3, mode="exact", B=B_PERM, seed=SEED_MAIN, keep_null=keep)
            print(fmt_res(f"{ed} pharma", res), flush=True)
            results[ed] = {k: v for k, v in res.items() if k != "null_draws"}
            if keep:
                write_csv(ROOT / "data" / "permutation_null_ZL.csv",
                          ["endpoint", "draw", "T"],
                          [(e, i, x) for e, xs in res["null_draws"].items() for i, x in enumerate(xs)])
        # positional profile
        prof = positional_profile(load_section(SHARED / "ZL3b-n.txt", "pharma"))
        print(f"== positional profile ZL pharma: instances={prof['instances']} "
              f"first obs={prof['obs_first']} exp={prof['exp_first']:.1f} "
              f"last obs={prof['obs_last']} exp={prof['exp_last']:.1f}", flush=True)
        results["positional"] = {k: v for k, v in prof.items() if k != "rows"}
        write_csv(ROOT / "data" / "positional_instances_ZL.csv",
                  ["page", "word", "k", "n_tokens", "first_pos", "last_pos"], prof["rows"])
    if stage in ("robust", "all"):
        paras = load_section(SHARED / "ZL3b-n.txt", "pharma")
        for label, kw in [("ZL k5", dict(k=5, mode="exact", B=1000)),
                          ("ZL stem", dict(k=3, mode="stem", B=1000)),
                          ("ZL comma-split", dict(k=3, mode="exact", B=1000))]:
            pp = load_section(SHARED / "ZL3b-n.txt", "pharma", comma_barrier=(label == "ZL comma-split"))
            res = run_pipeline(pp, seed=SEED_MAIN, **kw)
            print(fmt_res(label, res), flush=True)
            results[label] = {k: v for k, v in res.items()}
    if stage in ("sections", "all"):
        for sec in ["herbal", "balneological", "zodiac"]:
            paras = load_section(SHARED / "ZL3b-n.txt", sec)
            res = run_pipeline(paras, k=3, mode="exact", B=B_SECTIONS, seed=SEED_SECTIONS)
            print(fmt_res(f"ZL {sec}", res), flush=True)
            results[sec] = {k: v for k, v in res.items()}
    if stage in ("power", "all"):
        paras = load_section(SHARED / "ZL3b-n.txt", "pharma")
        corpus = make_corpus(paras, "exact")
        U = eligible_units(corpus, 3)
        zl = results.get("ZL") or {}
        ep = zl.get("endpoints", {}).get("E1", {})
        mu, sd = ep.get("null_mean", 0.0), ep.get("null_sd", 1.0)
        pw = stage_power(corpus, U, mu, sd)
        for name, d in pw.items():
            print(f"== power {name}: detected {d['detected']}/{d['trials']} "
                  f"mean T={d['mean_T']:+.5f} sd={d['sd_T']:.5f} thr={d['threshold']:+.5f}", flush=True)
        results["power"] = pw
    results["elapsed_s"] = __import__("time").time() - t0
    (ROOT / "data" / f"summary_{stage}.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"done in {results['elapsed_s']:.1f}s", flush=True)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
