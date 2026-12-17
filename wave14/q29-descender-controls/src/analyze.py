#!/usr/bin/env python3
"""Q29 text/data analysis: re-derivation of S134 gates, orientation audit, sign-flip audit."""
import csv, json, math
import numpy as np
from scipy import stats

D = "data/codex-134/resultats/"
OUT = "data/derived/"
import os; os.makedirs(OUT, exist_ok=True)

def load(name):
    with open(D + name, newline="") as fh:
        return list(csv.DictReader(fh))

def num(v):
    return None if v in ("", None) else float(v)

# ---------- re-derivation of the ink evaluation ----------
photo = load("photographs.csv")
rows = []
for r in photo:
    rows.append(dict(loc=r["loc"], eva=r["eva"], image=r["image"], oid=r["oid"],
                     truth=num(r["truth"]), votes=r["votes"], estimate=num(r["estimate"]),
                     error=num(r["error"])))

def ranks(values):
    ar = np.array(values)
    return (ar[:, None] > ar[None, :]).sum(axis=1) + .5 * (ar[:, None] == ar[None, :]).sum(axis=1)

def evaluate(rows):
    ok = [r for r in rows if r["error"] is not None]
    errors = [abs(r["error"]) for r in ok]
    good = sum(e <= 8 for e in errors)
    a, b = map(ranks, ([r["estimate"] for r in ok], [r["truth"] for r in ok]))
    rho = round(float(np.corrcoef(a, b)[0, 1]), 7) if len(ok) > 2 and min(np.ptp(a), np.ptp(b)) else 0.
    return dict(total=len(rows), returned=len(ok),
                reference_missing=sum(r["truth"] is None for r in rows),
                precise=good, coverage=len(ok) / len(rows), accuracy=good / max(1, len(ok)),
                rho=rho, mae=round(float(np.mean(errors)), 4) if ok else None,
                passed=bool(len(ok) >= max(30, .75 * len(rows)) and good >= .80 * len(ok) and rho >= .70))

base = evaluate(rows)
published = json.load(open(D + "ink.json"))
same = all((abs(base[k] - published[k]) < 1e-9 if isinstance(published[k], float) else base[k] == published[k]) for k in published)
out = {"ink_rederived": base, "ink_matches_published": same}

# orientation variants
noflip = [r for r in rows if r["loc"] != "f72r1.9.w1"]
flip_invalid = [dict(r, error=None, estimate=None) if r["loc"] == "f72r1.9.w1" else r for r in rows]
out["ink_no_flipped_label"] = evaluate(noflip)
out["ink_flipped_label_invalid"] = evaluate(flip_invalid)
pub2 = json.load(open(D + "without_right_edge_mismatch.json"))
out["without_mismatch_rederived"] = evaluate(noflip)
out["without_mismatch_matches"] = all(abs(out["without_mismatch_rederived"][k] - pub2[k]) < 1e-9 for k in pub2 if isinstance(pub2[k], float))

# alignment audit
align = load("alignment.csv")
diffs = [int(a["difference"]) for a in align]
out["alignment"] = dict(n=len(align), zero=sum(d == 0 for d in diffs), over10=sum(d > 10 for d in diffs),
                        max_diff=max(diffs), max_loc=align[int(np.argmax(diffs))]["location"])

# accuracy over the total, not only returned
out["accuracy_over_total"] = base["precise"] / base["total"]

# non-returned reasons
nr = [r for r in rows if r["error"] is None]
spread_bad = sum(1 for r in nr if r["votes"] and len(r["votes"].split()) >= 2 and (max(map(float, r["votes"].split())) - min(map(float, r["votes"].split()))) > 12)
too_few = sum(1 for r in nr if not r["votes"] or len(r["votes"].split()) < 2)
out["non_returned"] = dict(n=len(nr), spread_gt_12=spread_bad, fewer_than_2_votes=too_few,
                           other=len(nr) - spread_bad - too_few)

# signs
tr = [r["truth"] for r in rows]
est = [r["estimate"] for r in rows if r["estimate"] is not None]
pairs = [(r["estimate"], r["truth"]) for r in rows if r["estimate"] is not None]
out["signs"] = dict(truth_negative=sum(t < 0 for t in tr), truth_zero=sum(t == 0 for t in tr), truth_positive=sum(t > 0 for t in tr),
                    estimate_negative=sum(e < 0 for e in est), estimate_positive=sum(e > 0 for e in est),
                    opposite_signs=sum((e > 0) != (t > 0) and e != 0 and t != 0 for e, t in pairs))
# post-hoc sign coin: choose per-label sign that fits truth
signed_err = [abs(abs(e) - abs(t)) for e, t in pairs]
within8_signed = sum(x <= 8 for x in signed_err)
out["posthoc_sign_choice"] = dict(n=len(pairs), within8=within8_signed, frac=within8_signed / len(pairs),
                                  mean_abs_err=float(np.mean(signed_err)))
orig_err = [abs(e - t) for e, t in pairs]
out["original_within8"] = dict(n=len(pairs), within8=sum(x <= 8 for x in orig_err), mean_abs_err=float(np.mean(orig_err)))

# ---------- context test ----------
paired = load("paired.csv")
m = [int(p["margin"]) for p in paired]; wm = [int(p["whole_margin"]) for p in paired]
score = sum(2 if v > 0 else 1 if v == 0 else 0 for v in m)
whole = sum(2 if v > 0 else 1 if v == 0 else 0 for v in wm)
sheets = len({p["sheet"] for p in paired})
ctx = json.load(open(D + "context.json"))
out["context"] = dict(pairs=len(paired), blocks=sheets, score=score, accuracy=score / (2 * len(paired)),
                      whole=whole / (2 * len(paired)), right=sum(v > 0 for v in m), ties=sum(v == 0 for v in m),
                      wrong=sum(v < 0 for v in m), published=ctx["result"],
                      p_forward_pairs=ctx["result"]["pairs_p"], p_forward_blocks=ctx["result"]["block_p"],
                      p_reverse_pairs_approx=1 - ctx["result"]["pairs_p"], p_reverse_blocks_approx=1 - ctx["result"]["block_p"],
                      two_sided_pairs_illustrative=min(1, 2 * min(ctx["result"]["pairs_p"], 1 - ctx["result"]["pairs_p"])),
                      two_sided_blocks_illustrative=min(1, 2 * min(ctx["result"]["block_p"], 1 - ctx["result"]["block_p"])),
                      threshold_accuracy=0.60, threshold_whole=0.55, threshold_p=0.025)

# ---------- text controls ----------
checks = load("text_checks.csv")
known = [c for c in checks if not c["panel"].startswith(("null", "signal"))]
nulls = [c for c in checks if c["panel"] == "null"]
signals = [c for c in checks if c["panel"] == "signal"]
out["text_controls"] = dict(known=[(c["panel"].split("/")[-1][:40], float(c["accuracy"])) for c in known],
                            signal_pass=sum(c["passed"] == "True" for c in signals), signal_n=len(signals),
                            null_pass=sum(c["passed"] == "True" for c in nulls), null_n=len(nulls))

# ---------- Study D: ain vs aiin ----------
ain = [r["truth"] for r in rows if r["eva"].endswith("ain") and not r["eva"].endswith("aiin")]
aiin = [r["truth"] for r in rows if r["eva"].endswith("aiin")]
# careful: 'aiin' also endswith 'ain'? 'aiin'.endswith('ain') is True; exclude explicitly.
u = stats.mannwhitneyu(aiin, ain, alternative="two-sided", method="asymptotic")
rng = np.random.default_rng(20261216)
pool = np.array(ain + aiin); n1 = len(aiin)
obs = u.statistic
cnt = 0; N = 200000
for _ in range(N):
    perm = rng.permutation(pool)
    uu = stats.mannwhitneyu(perm[:n1], perm[n1:], alternative="two-sided", method="asymptotic").statistic
    # cheaper: rank-based; but keep for honesty with fixed seed -> too slow; use rank sums instead
    break
# Monte Carlo with rank sums (equivalent to U)
ranks_all = stats.rankdata(pool)
obs_r = ranks_all[:n1].sum()
cnt = 0
for _ in range(N):
    idx = rng.permutation(len(pool))[:n1]
    cnt += ranks_all[idx].sum() >= obs_r
p_mc = min(1.0, 2 * min(cnt, N - cnt) / N)
out["studyD"] = dict(ain_n=len(ain), aiin_n=len(aiin), ain_median=float(np.median(ain)), aiin_median=float(np.median(aiin)),
                     ain_mean=float(np.mean(ain)), aiin_mean=float(np.mean(aiin)),
                     U=float(u.statistic), p_asymptotic=float(u.pvalue), p_montecarlo=p_mc, mc_draws=N,
                     rank_biserial=float(2 * u.statistic / (len(ain) * len(aiin)) - 1))
lens = [len(r["eva"]) for r in rows]
rho_len = stats.spearmanr(lens, tr)
out["studyD"]["spearman_truth_vs_eva_length"] = dict(rho=float(rho_len.statistic), p=float(rho_len.pvalue))
# page-stratified sign test
from collections import defaultdict
pages = defaultdict(dict)
for r in rows:
    page = r["loc"].split(".w")[0]
    page = page.rsplit(".", 1)[0]
    kind = "aiin" if r["eva"].endswith("aiin") else "ain"
    pages[page].setdefault(kind, []).append(r["truth"])
common = {k: v for k, v in pages.items() if len(v) == 2}
diffs_sign = [np.mean(v["aiin"]) > np.mean(v["ain"]) for v in common.values()]
k = sum(diffs_sign); n = len(diffs_sign)
binom = stats.binomtest(k, n, 0.5, alternative="two-sided") if n else None
out["studyD"]["page_pairs"] = dict(n_pages=n, aiin_gt_ain=k, p=float(binom.pvalue) if binom else None)

json.dump(out, open(OUT + "analysis.json", "w"), indent=2, default=float)
print(json.dumps(out, indent=1, default=float)[:12000])
