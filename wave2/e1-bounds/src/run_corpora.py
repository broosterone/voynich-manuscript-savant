#!/usr/bin/env python3
"""E1 bounds: measure S_edge and S_dep on one corpus.

Permutation tests (999 permutations), line-level bootstrap 99% CIs, and the
pre-registered equal-size truncation at 20,000 words.
"""
from __future__ import annotations

import argparse
import json

import numpy as np

from vstats import (bootstrap_delta, count_words, delta_test, load_text_lines,
                    load_tokens_jsonl, normalised, prepare)


def rewrap_lines(lines, lengths, seed):
    """Concatenate all words and re-split into lines with the given lengths."""
    words = [w for line in lines for w in line]
    rng = np.random.default_rng(seed)
    out, i, j = [], 0, 0
    while i < len(words):
        n = int(lengths[j % len(lengths)])
        j += 1
        chunk = words[i:i + n]
        if chunk:
            out.append(chunk)
        i += n
    return out


def truncate_lines(lines, n_words):
    out, total = [], 0
    for line in lines:
        out.append(line)
        total += len(line)
        if total >= n_words:
            break
    return out


def measure(lines, seed, n_perm, n_boot, n_perm_boot):
    rng = np.random.default_rng(seed)
    out = {"n_words": count_words(lines), "n_lines": len(lines), "stats": {}}
    for kind in ("edge", "dep"):
        res = delta_test(rng, lines, kind, n_perm)
        x, y, groups, k, stat = prepare(lines, kind)
        res["normalised"] = normalised(res["delta"], x, y, k)
        res["bootstrap"] = bootstrap_delta(rng, lines, kind, n_boot, n_perm_boot)
        out["stats"][kind] = res
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--name", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--format", choices=["jsonl", "text"], default="text")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--n-perm", type=int, default=999)
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--n-perm-boot", type=int, default=10)
    ap.add_argument("--truncate", type=int, default=20000)
    ap.add_argument("--rewrap-lengths", default=None,
                    help="post-hoc sensitivity: re-split all words into lines with these lengths")
    ap.add_argument("--rewrap-seed", type=int, default=20261216)
    args = ap.parse_args(argv)

    lines = load_tokens_jsonl(args.input) if args.format == "jsonl" else load_text_lines(args.input)
    if args.rewrap_lengths:
        with open(args.rewrap_lengths, encoding="utf-8") as f:
            rl = [int(x) for x in f.read().split()]
        lines = rewrap_lines(lines, rl, args.rewrap_seed)
        args.truncate = 0
    result = {"name": args.name, "input": args.input, "config": vars(args)}
    print(f"[{args.name}] full corpus: {count_words(lines)} words", flush=True)
    result["full"] = measure(lines, args.seed, args.n_perm, args.n_boot, args.n_perm_boot)
    if args.truncate and count_words(lines) > args.truncate:
        sub = truncate_lines(lines, args.truncate)
        print(f"[{args.name}] truncated: {count_words(sub)} words", flush=True)
        result["truncated"] = measure(sub, args.seed + 1, args.n_perm, args.n_boot, args.n_perm_boot)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    for scope in ("full", "truncated"):
        if scope not in result:
            continue
        r = result[scope]
        for kind in ("edge", "dep"):
            s = r["stats"][kind]
            print(f"[{args.name}/{scope}/{kind}] n={s['n']} delta={s['delta']:.4f} bits "
                  f"p={s['p']:.4f} CI99=[{s['bootstrap']['ci99_lo']:.4f},{s['bootstrap']['ci99_hi']:.4f}]",
                  flush=True)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
