"""Q56 Part A: within-line grids on ZL/IT, unit and context robustness, calibration.

Runs (pre-registered in PRE-REGISTRATION.md):
  A1 = U1 x M1, A2 = U2 x M1, A3 = U1 x M2 on ZL and IT;
  positive calibration on Latin wrapped to ZL line lengths (imposed grids);
  negative calibration on Timm/Schinner wrapped the same way;
  context gain (M2 - M1) per corpus.
Outputs data/part_a.json and data/part_a_grids.csv.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gridlib as G

DATA = HERE.parent / "data"
MIN_UNITS = 16
THRESH = 0.10


def accepted(agg):
    return {k: v for k, v in agg.items() if v["gain"] >= THRESH and v["ci_lo"] > 0}


def run_condition(name, train_units, test_units, order):
    model = G.Markov(train_units, order)
    stats = [G.line_deltas(u, model) for u in test_units]
    agg = G.aggregate(stats)
    acc = accepted(agg)
    return {
        "name": name, "order": order, "n_train": len(train_units),
        "n_test": len(test_units), "n_accepted": len(acc),
        "accepted": sorted(f"{c}-{d}" for (c, d) in acc),
        "best": max(agg.items(), key=lambda kv: kv[1]["gain"]) if agg else None,
        "grids": {f"{c}-{d}": v for (c, d), v in agg.items()},
    }


def context_gain(train_units, test_units):
    m1 = G.Markov(train_units, 1)
    m2 = G.Markov(train_units, 2)
    vals, wts = [], []
    for u in test_units:
        n = len(u)
        if n < 3:
            continue
        s1 = sum(m1.logp(u[k], u[k - 1]) for k in range(2, n))
        s2 = sum(m2.logp(u[k], u[k - 1], u[k - 2]) for k in range(2, n))
        vals.append((s2 - s1) / (n - 2))
        wts.append(n - 2)
    vals = np.array(vals); wts = np.array(wts)
    mean = float((vals * wts).sum() / wts.sum())
    rng = np.random.default_rng(G.SEED)
    boots = np.empty(1999)
    idx = rng.integers(0, len(vals), size=(1999, len(vals)))
    for b in range(1999):
        ib = idx[b]
        boots[b] = (vals[ib] * wts[ib]).sum() / wts[ib].sum()
    lo, hi = np.percentile(boots, [0.5, 99.5])
    return {"gain_bits": mean, "ci_lo": float(lo), "ci_hi": float(hi), "n_lines": len(vals)}


def recovery_table(model, test_units, n_boot=999):
    """Positive calibration: impose each grid on every line; the inverse must be accepted."""
    vals = {}
    wts = {}
    for u in test_units:
        n = len(u)
        perms = G.all_perms(n)
        for k, p in perms.items():
            C, d = k
            inv_key = (C, "inv" if d == "fwd" else "fwd")
            if inv_key not in perms:
                continue
            q = perms[inv_key]
            su = [u[p[t]] for t in range(n)]
            base_sum, ntr = G.mar_kod(su, model)
            rec_sum, ntr2 = G.mar_kod([su[q[t]] for t in range(n)], model)
            if ntr == 0 or ntr2 != ntr:
                continue
            vals.setdefault(k, []).append(rec_sum / ntr - base_sum / ntr)
            wts.setdefault(k, []).append(ntr)
    rng = np.random.default_rng(G.SEED)
    out = {}
    for k, vlist in vals.items():
        v = np.array(vlist)
        w = np.array(wts[k])
        mean = float((v * w).sum() / w.sum())
        idx = rng.integers(0, len(v), size=(n_boot, len(v)))
        boots = np.array([(v[ib] * w[ib]).sum() / w[ib].sum() for ib in idx])
        lo = float(np.percentile(boots, 0.5))
        out[f"{k[0]}-{k[1]}"] = bool(mean >= THRESH and lo > 0)
    return out


def main():
    lines = G.load_lines()
    zl_all = lines["ZL"]
    results = {"conditions": {}, "calibration": {}, "context_gain": {}}
    csv_rows = []

    # ---- manuscript conditions
    for corpus in ("ZL", "IT"):
        recs = lines[corpus]
        for mode in ("U1", "U2"):
            units = [G.group_units(r["units"], mode) for r in recs]
            keep = [(r, u) for r, u in zip(recs, units) if len(u) >= MIN_UNITS]
            recs_k = [r for r, _ in keep]
            units_k = [u for _, u in keep]
            # split by quire on the kept records
            quire_order = []
            for r in recs_k:
                if r["quire"] not in quire_order:
                    quire_order.append(r["quire"])
            qassign = {q: ("TRAIN" if i % 2 == 0 else "TEST") for i, q in enumerate(quire_order)}
            train = [u for r, u in zip(recs_k, units_k) if qassign[r["quire"]] == "TRAIN"]
            test = [u for r, u in zip(recs_k, units_k) if qassign[r["quire"]] == "TEST"]
            orders = (1, 2) if mode == "U1" else (1,)
            for order in orders:
                name = f"{corpus}-{mode}-M{order}"
                res = run_condition(name, train, test, order)
                results["conditions"][name] = res
                for k, v in res["grids"].items():
                    csv_rows.append([name, k, v["gain"], v["ci_lo"], v["ci_hi"], v["n_lines"]])
                print(name, "train", len(train), "test", len(test),
                      "accepted", res["n_accepted"], res["accepted"][:6])

    # ---- calibration corpora wrapped to ZL line lengths
    latin = G.latin_units(DATA / "latin_pg218.txt", "U1")
    timm = G.latin_units(DATA / "timm_selfcitation.txt", "U1")
    for mode in ("U1", "U2"):
        zl_lengths = [len(G.group_units(r["units"], mode)) for r in zl_all]
        for cname, seq in (("LATIN", latin), ("TIMM", timm)):
            if mode == "U2":
                seq = G.group_units("".join(seq), mode)
            wrapped = G.wrap_to_lengths(seq, zl_lengths)
            half = len(wrapped) // 2
            train, test = wrapped[:half], wrapped[half:]
            model = G.Markov(train, 1)
            # positive control: impose each grid, require recovery of its inverse;
            # negative control: natural Timm lines, no grid may be accepted (run_condition)
            rec = recovery_table(model, test)
            natural = run_condition(f"CAL-{cname}-{mode}-M1-natural", train, test, 1)
            results["calibration"][f"{cname}-{mode}"] = {
                "recovered": rec, "n_recovered": sum(rec.values()),
                "natural_accepted": natural["n_accepted"],
                "natural_accepted_keys": natural["accepted"],
                "n_test": len(test),
            }
            print(f"CAL-{cname}-{mode}", "test lines", len(test),
                  "recovered", sum(rec.values()), "/", len(rec),
                  "natural accepted", natural["n_accepted"])

    # ---- context gain per corpus (U1)
    for corpus in ("ZL", "IT"):
        recs = lines[corpus]
        units = [G.group_units(r["units"], "U1") for r in recs]
        keep = [(r, u) for r, u in zip(recs, units) if len(u) >= MIN_UNITS]
        qo = []
        for r, _ in keep:
            if r["quire"] not in qo:
                qo.append(r["quire"])
        qa = {q: i % 2 == 0 for i, q in enumerate(qo)}
        train = [u for r, u in keep if qa[r["quire"]]]
        test = [u for r, u in keep if not qa[r["quire"]]]
        results["context_gain"][corpus] = context_gain(train, test)
        print("context gain", corpus, results["context_gain"][corpus])
    for cname, seq in (("LATIN", latin), ("TIMM", timm)):
        wrapped = G.wrap_to_lengths(seq, [len(r["units"]) for r in zl_all])
        half = len(wrapped) // 2
        results["context_gain"][cname] = context_gain(wrapped[:half], wrapped[half:])
        print("context gain", cname, results["context_gain"][cname])

    with open(DATA / "part_a.json", "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=1)
    with open(DATA / "part_a_grids.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["condition", "grid", "gain", "ci_lo", "ci_hi", "n_lines"])
        w.writerows(csv_rows)
    print("done")


if __name__ == "__main__":
    main()
