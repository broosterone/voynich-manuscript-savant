#!/usr/bin/env python3
"""Collect the M5 JSON results into the markdown tables used in ../REPORT.md."""
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as fh:
        return json.load(fh)


def main():
    a = load("exp_a.json")
    b = load("exp_b.json")
    c = load("exp_c_hom.json")
    d = load("exp_d_dilution.json")
    e = load("exp_e.json")
    print("## plain Latin")
    p = a["plain"]
    print(f"S_dep {p['S_dep']['delta']:.4f} (p {p['S_dep']['p']:.3f}) h2 {p['h2']:.4f} F7b {p['F7b']['NMI']:.4f}")
    print()
    print("## A - class calibration")
    print("| C | K | S_dep | p | h2 | F7b |")
    print("|---|---:|---:|---:|---:|---:|")
    for r in a["grid"]:
        print(f"| {r['C']} | {r['K']} | {r['S_dep']['delta']:.4f} | {r['S_dep']['p']:.3f} | {r['h2']:.4f} | {r['F7b']['NMI']:.4f} |")
    print()
    print("## B - greedy path")
    print("| K | S_dep | p | h2 | F7b |")
    print("|---|---:|---:|---:|---:|")
    for r in b["path"][:14]:
        print(f"| {r['K']} | {r['S_dep']:.4f} | {r['p']:.3f} | {r['h2']:.4f} | {r['F7b']:.4f} |")
    cf = b["crossing_full"]
    print(f"crossing K={cf['K']} full S_dep={cf['S_dep']['delta']:.4f} p={cf['S_dep']['p']:.3f} h2={cf['h2']:.4f} F7b={cf['F7b']['NMI']:.4f}")
    print()
    print("## C - homophonic")
    print("| K req | K act | S_dep mean | S_dep max | h2 mean | F7b mean |")
    print("|---|---:|---:|---:|---:|---:|")
    by = {}
    for r in c["grid"]:
        by.setdefault(r["K_request"], []).append(r)
    for K in sorted(by):
        rs = by[K]
        print(f"| {K} | {rs[0]['K']} | {statistics.mean(x['S_dep'] for x in rs):.4f} | {max(x['S_dep'] for x in rs):.4f} | {statistics.mean(x['h2'] for x in rs):.3f} | {statistics.mean(x['F7b'] for x in rs):.4f} |")
    print()
    print("## D - dilution")
    print("| C | h | K | S_dep mean | h2 mean |")
    print("|---|---:|---:|---:|---:|")
    by = {}
    for r in d["grid"]:
        by.setdefault((r["C"], r["h"]), []).append(r)
    for key in sorted(by):
        rs = by[key]
        print(f"| {key[0]} | {key[1]} | {rs[0]['K']} | {statistics.mean(x['S_dep'] for x in rs):.4f} | {statistics.mean(x['h2'] for x in rs):.3f} |")
    print()
    print("## E - variants")
    print("| variant | K | S_dep | p | h2 | F7b |")
    print("|---|---:|---:|---:|---:|---:|")
    for k, r in e.items():
        print(f"| {k} | {r['K']} | {r['S_dep']:.4f} | {r['p']:.3f} | {r['h2']:.4f} | {r['F7b']:.4f} |")


if __name__ == "__main__":
    main()
