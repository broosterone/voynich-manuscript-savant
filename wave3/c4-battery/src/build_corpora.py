#!/usr/bin/env python3
"""Build the 7 corpora of the C4 battery from read-only sources.

Writes data/corpora_full.json and data/corpora_sample.json (20,000-token samples).
Nothing outside wave3/c4-battery/ is written.
"""
import hashlib
import json
import os
import random
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ivtff  # copied from wave2/b6-line-grammar/src/ivtff.py

WS = Path("/home/one/.openclaw/workspace")
PROJ = WS / "projects" / "voynich-assault-2026-12-16"
DATA = PROJ / "wave3" / "c4-battery" / "data"
DATA.mkdir(parents=True, exist_ok=True)

SEED = 20261216
TARGET = 20000
P_META = re.compile(r"^[@+=&*]P")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def eva_token(tok):
    """Apostrophes removed; keep only tokens that are pure EVA letters a-z."""
    tok = tok.replace("'", "")
    return tok if re.fullmatch(r"[a-z]+", tok) else None


def prose_words(line):
    s = unicodedata.normalize("NFD", line)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z]+", " ", s)
    return s.split()


def load_ivtff(path):
    parsed = ivtff.parse_file(str(path), path.name)
    lines = []
    for page in parsed["page_order"]:
        rec = parsed["pages"][page]
        for lineno in sorted(rec["lines"]):
            entry = rec["lines"][lineno]
            if not P_META.match(entry["meta"]):
                continue
            toks = [t for t in (eva_token(x) for x in entry["tokens"]) if t]
            if toks:
                lines.append(toks)
    return lines


def load_flat_eva(path):
    lines = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            toks = [t for t in (eva_token(x) for x in raw.split()) if t]
            if toks:
                lines.append(toks)
    return lines


def load_prose(path, start_marker=None, end_marker=None):
    lines = []
    active = start_marker is None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            if start_marker and start_marker in raw:
                active = True
                continue
            if end_marker and end_marker in raw:
                break
            if not active:
                continue
            toks = prose_words(raw)
            if toks:
                lines.append(toks)
    return lines


def take_sample(lines, target=TARGET):
    out, n = [], 0
    for ln in lines:
        out.append(list(ln))
        n += len(ln)
        if n >= target:
            break
    return out, n


def main():
    zl = load_ivtff(WS / "tmp" / "voynich-2026-12-16" / "ZL3b-n.txt")
    it = load_ivtff(WS / "tmp" / "voynich-2026-12-16" / "IT2a-n.txt")
    naibbe = load_flat_eva(PROJ / "wave1" / "c1-naibbe" / "data" / "naibbe_ciphertext.txt")
    timm = load_flat_eva(PROJ / "wave2" / "e1-bounds" / "data" / "timm_selfcitation.txt")
    latin = load_prose(PROJ / "wave2" / "e1-bounds" / "data" / "latin_pg218.txt")
    italian = load_prose(
        DATA / "pg45334_raw.txt",
        start_marker="START OF THE PROJECT GUTENBERG EBOOK",
        end_marker="END OF THE PROJECT GUTENBERG EBOOK",
    )

    full = {"ZL": zl, "IT": it, "NAIBBE": naibbe, "TIMM": timm, "LATIN": latin, "ITALIAN": italian}

    # equal-size samples; SHUF_V shuffles the ZL sample's words within its lines
    sample, sizes = {}, {}
    for cid, lines in full.items():
        s, n = take_sample(lines)
        sample[cid] = s
        sizes[cid] = n

    rng = random.Random(SEED)
    shuf = []
    for ln in sample["ZL"]:
        words = list(ln)
        rng.shuffle(words)
        shuf.append(words)
    sample["SHUF_V"] = shuf
    sizes["SHUF_V"] = sum(len(x) for x in shuf)

    # full-size word-shuffled ZL (same seed; different line sequence than the sample)
    rng_full = random.Random(SEED)
    shuf_full = []
    for ln in zl:
        words = list(ln)
        rng_full.shuffle(words)
        shuf_full.append(words)
    full["SHUF_V"] = shuf_full

    def dump(obj, path):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(obj, fh)

    dump({k: v for k, v in full.items()}, DATA / "corpora_full.json")
    dump(sample, DATA / "corpora_sample.json")

    hashes = []
    for p in [
        WS / "tmp" / "voynich-2026-12-16" / "ZL3b-n.txt",
        WS / "tmp" / "voynich-2026-12-16" / "IT2a-n.txt",
        PROJ / "wave1" / "c1-naibbe" / "data" / "naibbe_ciphertext.txt",
        PROJ / "wave2" / "e1-bounds" / "data" / "timm_selfcitation.txt",
        PROJ / "wave2" / "e1-bounds" / "data" / "latin_pg218.txt",
        DATA / "pg45334_raw.txt",
    ]:
        hashes.append(f"{md5(p)}  {p}")
    (DATA / "input_hashes.txt").write_text("\n".join(hashes) + "\n", encoding="utf-8")

    summary = {k: {"lines": len(sample[k]), "tokens": sizes[k]} for k in sample}
    summary_full = {k: {"lines": len(v), "tokens": sum(len(x) for x in v)} for k, v in full.items()}
    dump({"sample": summary, "full": summary_full}, DATA / "corpus_summary.json")
    print(json.dumps({"sample": summary, "full": summary_full}, indent=2))


if __name__ == "__main__":
    main()
