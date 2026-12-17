#!/usr/bin/env python3
"""Run the 17-signature battery on ZL, IT, Latin, Italian, Naibbe and Timm.

Read-only inputs:
  wave3/c4-battery/data/corpora_full.json  (tokenized lines: ZL, IT, LATIN,
                                            ITALIAN, NAIBBE, TIMM, SHUF_V)

Outputs (inside this workstream folder only):
  data/results.json     point estimates for every corpus x layout
  data/bootstrap.json   line-bootstrap CIs (B resamples)
  data/shuffled.json    within-line word-shuffle null for every corpus
  data/table.md         primary-layout markdown table
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from vmetrics import SIGNATURE_KEYS, evaluate_17  # noqa: E402

WS = Path("/home/one/.openclaw/workspace")
PROJ = WS / "projects" / "voynich-assault-2026-12-16"
CORPORA_JSON = PROJ / "wave3" / "c4-battery" / "data" / "corpora_full.json"
DATA = HERE.parent / "data"

CORPORA = ["ZL", "IT", "LATIN", "ITALIAN", "NAIBBE", "TIMM"]
N_TOKENS = 11500
SEED = 20261216


def load_corpora() -> dict[str, list[list[str]]]:
    raw = json.loads(CORPORA_JSON.read_text())
    return {k: raw[k] for k in CORPORA}


def sample_lines(lines: list[list[str]], n_tokens: int) -> list[list[str]]:
    """Deterministic even spread over the corpus: keep whole lines at a fixed
    line stride until n_tokens is reached; truncate the final line."""
    total = sum(len(x) for x in lines)
    if total <= n_tokens:
        return [list(x) for x in lines]
    mean = total / len(lines)
    need = max(1, int(round(n_tokens / mean)))
    stride = len(lines) / need
    out, count, j = [], 0, 0
    while count < n_tokens and j < need:
        idx = min(len(lines) - 1, int(j * stride))
        out.append(list(lines[idx]))
        count += len(lines[idx])
        j += 1
    # exact cap
    capped, count = [], 0
    for ln in out:
        if count + len(ln) <= n_tokens:
            capped.append(ln)
            count += len(ln)
        else:
            capped.append(ln[: n_tokens - count])
            break
    return [ln for ln in capped if ln]


def flatten(lines: list[list[str]]) -> list[str]:
    return [w for ln in lines for w in ln]


def rewrap(tokens: list[str], lengths: list[int]) -> list[list[str]]:
    out, pos = [], 0
    i = 0
    while pos < len(tokens):
        L = lengths[i % len(lengths)]
        chunk = tokens[pos: pos + L]
        if chunk:
            out.append(chunk)
        pos += L
        i += 1
    return out


def make_pages(lines: list[list[str]]) -> list[dict]:
    """Break = end of layout line (the tokenized corpora keep no <-> markers)."""
    return [{
        "lines": [ln for ln in lines],
        "breaks": [[len(ln) - 1] for ln in lines],
        "para_end": [False] * len(lines),
    }]


def split_even_odd(lines: list[list[str]]) -> tuple[list[list[str]], list[list[str]]]:
    even = [ln for i, ln in enumerate(lines) if i % 2 == 0]
    odd = [ln for i, ln in enumerate(lines) if i % 2 == 1]
    return even, odd


def evaluate_lines(lines: list[list[str]], shuffles: int, seed: int) -> dict:
    even, odd = split_even_odd(lines)
    even_vocab = {w for ln in even for w in ln}
    rng = random.Random(seed)
    return evaluate_17(make_pages(odd), even_vocab, rng, shuffles=shuffles)


def shuffle_within_lines(lines: list[list[str]], seed: int) -> list[list[str]]:
    rng = random.Random(seed)
    out = []
    for ln in lines:
        w = list(ln)
        rng.shuffle(w)
        out.append(w)
    return out


def bootstrap(lines: list[list[str]], n_boot: int, shuffles: int, seed: int) -> dict:
    even, odd = split_even_odd(lines)
    even_vocab = {w for ln in even for w in ln}
    rng = random.Random(seed)
    draws = []
    n = len(odd)
    for b in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        resampled = [odd[i] for i in idx]
        draws.append(evaluate_17(make_pages(resampled), even_vocab, rng, shuffles=shuffles))
    out = {}
    for k in SIGNATURE_KEYS:
        vals = sorted(d[k] for d in draws)
        out[k] = {
            "lo": vals[int(0.025 * (len(vals) - 1))],
            "hi": vals[int(0.975 * (len(vals) - 1))],
            "median": vals[len(vals) // 2],
        }
    return out


def build_layouts(sampled: dict[str, list[list[str]]]) -> dict[str, dict[str, list[list[str]]]]:
    zl_lengths = [len(ln) for ln in sampled["ZL"]]
    layouts = {}
    for name, lines in sampled.items():
        toks = flatten(lines)
        layouts[name] = {
            "natural": lines,
            "zl": rewrap(toks, zl_lengths),
        }
    return layouts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", default="zl", choices=["zl", "natural", "both"])
    ap.add_argument("--bootstrap", type=int, default=0)
    ap.add_argument("--bootstrap-shuffles", type=int, default=3)
    ap.add_argument("--shuffles", type=int, default=6)
    ap.add_argument("--shuffle-control", action="store_true")
    args = ap.parse_args()

    raw = load_corpora()
    sampled = {k: sample_lines(v, N_TOKENS) for k, v in raw.items()}
    layouts = build_layouts(sampled)
    layout_names = ["zl", "natural"] if args.layout == "both" else [args.layout]

    results = {}
    for name in CORPORA:
        results[name] = {}
        for lname in layout_names:
            lines = layouts[name][lname]
            results[name][lname] = {
                "lines": len(lines),
                "tokens": sum(len(x) for x in lines),
                "values": evaluate_lines(lines, args.shuffles, SEED),
            }
        print(f"[point] {name} done", flush=True)

    (DATA / "results.json").write_text(json.dumps({
        "meta": {"n_tokens": N_TOKENS, "seed": SEED, "layouts": layout_names,
                 "shuffles": args.shuffles, "source": str(CORPORA_JSON)},
        "results": results,
    }, indent=2))

    if args.shuffle_control:
        shuffled = {}
        for name in CORPORA:
            for lname in layout_names:
                sl = shuffle_within_lines(layouts[name][lname], SEED)
                shuffled[f"{name}|{lname}"] = evaluate_lines(sl, args.shuffles, SEED)
        (DATA / "shuffled.json").write_text(json.dumps(shuffled, indent=2))

    if args.bootstrap:
        boot = {}
        for name in CORPORA:
            for lname in layout_names:
                boot[f"{name}|{lname}"] = bootstrap(
                    layouts[name][lname], args.bootstrap, args.bootstrap_shuffles, SEED)
                print(f"[boot] {name}|{lname} done", flush=True)
        (DATA / "bootstrap.json").write_text(json.dumps(boot, indent=2))

    # markdown table for the primary layout
    prim = layout_names[0]
    lines_md = ["| signature | " + " | ".join(CORPORA) + " |",
                "|---|" + "---|" * len(CORPORA)]
    for k in SIGNATURE_KEYS:
        row = [str(results[c][prim]["values"][k]) for c in CORPORA]
        lines_md.append(f"| {k} | " + " | ".join(row) + " |")
    (DATA / "table.md").write_text("\n".join(lines_md) + "\n")
    print("\n".join(lines_md))


if __name__ == "__main__":
    main()
