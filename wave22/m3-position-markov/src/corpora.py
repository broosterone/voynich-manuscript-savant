#!/usr/bin/env python3
"""G3 positional null: corpus loading.

Reuses the C4 battery preprocessing exactly:
- IVTFF (ZL, IT) via ivtff.py (copied from wave2/b6-line-grammar/src).
- EVA token filter: apostrophes removed, keep only [a-z]+ tokens.
- Prose (Latin): NFD, strip combining marks, lowercase, non a-z -> separator.
- Equal-size sample: first complete lines with cumulative clean tokens >= 20,000.

Read-only inputs:
  /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt
  /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt
  <project>/wave2/e1-bounds/data/latin_pg218.txt
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import ivtff

WS = Path("/home/one/.openclaw/workspace")
SHARED = WS / "tmp" / "voynich-2026-12-16"
PROJ = WS / "projects" / "voynich-assault-2026-12-16"
TARGET = 20000
P_META = re.compile(r"^[@+=&*]P")


def eva_token(tok: str):
    """Apostrophes removed; keep only tokens that are pure EVA letters a-z."""
    tok = tok.replace("'", "")
    return tok if re.fullmatch(r"[a-z]+", tok) else None


def prose_words(line: str):
    s = unicodedata.normalize("NFD", line)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z]+", " ", s)
    return s.split()


def load_ivtff(path: Path):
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


def load_prose(path: Path):
    lines = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            toks = prose_words(raw)
            if toks:
                lines.append(toks)
    return lines


def take_sample(lines, target: int = TARGET):
    """First complete lines with cumulative token count >= target (C4 rule)."""
    out, n = [], 0
    for ln in lines:
        out.append(list(ln))
        n += len(ln)
        if n >= target:
            break
    return out, n


def corpus_paths():
    return {
        "ZL": ("ivtff", SHARED / "ZL3b-n.txt"),
        "IT": ("ivtff", SHARED / "IT2a-n.txt"),
        "LATIN": ("prose", PROJ / "wave2" / "e1-bounds" / "data" / "latin_pg218.txt"),
    }


def load_corpus(cid: str, full: bool = False):
    kind, path = corpus_paths()[cid]
    lines = load_ivtff(path) if kind == "ivtff" else load_prose(path)
    if full:
        return lines
    sample, n = take_sample(lines)
    return sample
