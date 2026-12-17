#!/usr/bin/env python3
"""Secondary check: the 17-signature battery on Currier B only (the setting
quoted by PR #8), with the ZL_B line layout as reference.

Read-only inputs: ZL3b-n.txt / IT2a-n.txt headers (page -> Currier language)
and wave1/b1-corpus/data/tokens_{zl,it}.jsonl.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_battery import (  # noqa: E402
    CORPORA, SEED, evaluate_lines, flatten, load_corpora, rewrap, sample_lines,
)
from vmetrics import SIGNATURE_KEYS  # noqa: E402

WS = Path("/home/one/.openclaw/workspace")
PROJ = WS / "projects" / "voynich-assault-2026-12-16"
SHARED = WS / "tmp" / "voynich-2026-12-16"
DATA = HERE.parent / "data"
N_TOKENS = 11500


def page_lang(path: Path) -> dict[str, str]:
    m = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        hm = re.match(r"^<(f[^.>]+)>\s+<!\s*(.*?)>\s*$", line.strip())
        if hm:
            kv = dict(re.findall(r"\$([A-Z])=([A-Za-z0-9]+)", hm.group(2)))
            m[hm.group(1)] = kv.get("L", "?")
    return m


def eva_token(tok: str):
    tok = tok.replace("'", "")
    return tok if re.fullmatch(r"[a-z]+", tok) else None


def load_currier(name: str, lang: str) -> list[list[str]]:
    langs = page_lang(SHARED / ("ZL3b-n.txt" if name == "ZL" else "IT2a-n.txt"))
    lines = []
    for raw in (PROJ / "wave1" / "b1-corpus" / "data" / f"tokens_{name.lower()}.jsonl").read_text().splitlines():
        r = json.loads(raw)
        if not re.match(r"^[@+=&*]P", r["meta"]):
            continue
        if langs.get(r["page"]) != lang:
            continue
        toks = [t for t in (eva_token(x) for x in r["tokens"]) if t]
        if toks:
            lines.append(toks)
    return lines


def main() -> None:
    zl_b = load_currier("ZL", "B")
    it_b = load_currier("IT", "B")
    zl_s = sample_lines(zl_b, N_TOKENS)
    layout = [len(ln) for ln in zl_s]
    raw = load_corpora()
    lines_by_corpus = {
        "ZL_B": zl_s,
        "IT_B": rewrap(flatten(sample_lines(it_b, N_TOKENS)), layout)[: len(layout)],
    }
    for c in CORPORA[2:]:
        lines_by_corpus[c] = rewrap(flatten(sample_lines(raw[c], N_TOKENS)), layout)[: len(layout)]

    vals = {}
    for c, lines in lines_by_corpus.items():
        lines = lines[: len(layout)]
        vals[c] = evaluate_lines(lines, 6, SEED)
        print(f"[currierB] {c} done", flush=True)

    order = ["ZL_B", "IT_B", "LATIN", "ITALIAN", "NAIBBE", "TIMM"]
    controls = order[2:]
    summary = {}
    for sig in SIGNATURE_KEYS:
        v = {c: vals[c][sig] for c in order}
        ctrl = [v[c] for c in controls]
        lo, hi = min(ctrl), max(ctrl)
        zl, it = v["ZL_B"], v["IT_B"]
        same = (zl < lo and it < lo) or (zl > hi and it > hi)
        summary[sig] = {"values": v, "range": [lo, hi], "range_rule": bool(same),
                        "pass_ZL_B": lo <= zl <= hi, "pass_IT_B": lo <= it <= hi}
    n_pass_zl = sum(1 for s in summary.values() if s["pass_ZL_B"])
    n_pass_it = sum(1 for s in summary.values() if s["pass_IT_B"])
    out = {"n_tokens": sum(layout), "lines": len(layout),
           "layout": "ZL_B sampled own lines; every other corpus rewrapped",
           "pass_ZL_B": n_pass_zl, "pass_IT_B": n_pass_it, "signatures": summary}
    (DATA / "currier_b.json").write_text(json.dumps(out, indent=2))
    print(f"pass ZL_B {n_pass_zl}/17, IT_B {n_pass_it}/17")
    print("range rule:", [s for s, e in summary.items() if e["range_rule"]])


if __name__ == "__main__":
    main()
