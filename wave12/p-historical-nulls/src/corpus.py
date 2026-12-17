#!/usr/bin/env python3
"""Corpus loading and normalisation for the historical null suite.

All texts are reduced to lowercase ASCII words (NFD, combining marks
stripped, a-few-language-specific letters folded).  The Voynich is read from
the shared ZL3b-n.txt transliteration; historical texts from the raw files in
data/raw/.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
WS = Path("/home/one/.openclaw/workspace")
SHARED = WS / "tmp" / "voynich-2026-12-16"
sys.path.insert(0, str(HERE))
import ivtff  # noqa: E402

RAW = PROJ / "data" / "raw"
P_META = re.compile(r"^[@+=&*]P")

FOLD = {"ß": "ss", "æ": "ae", "œ": "oe", "ø": "o", "đ": "d", "ð": "d",
        "þ": "th", "ł": "l", "ı": "i", "ŋ": "n", "ĳ": "ij"}


# --------------------------------------------------------------------------
# Voynich
# --------------------------------------------------------------------------
def load_voynich(path: Path | None = None):
    """Return lines of EVA words from the ZL transliteration."""
    path = path or SHARED / "ZL3b-n.txt"
    parsed = ivtff.parse_file(str(path), path.name)
    lines = []
    for page in parsed["page_order"]:
        rec = parsed["pages"][page]
        for lineno in sorted(rec["lines"]):
            entry = rec["lines"][lineno]
            if not P_META.match(entry["meta"]):
                continue
            toks = []
            for tok in entry["tokens"]:
                tok = tok.replace("'", "")
                if re.fullmatch(r"[a-z]+", tok):
                    toks.append(tok)
            if toks:
                lines.append(toks)
    return lines


# --------------------------------------------------------------------------
# Historical prose
# --------------------------------------------------------------------------
def normalize(text: str):
    """Text -> list of lowercase ASCII words."""
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    for a, b in FOLD.items():
        text = text.replace(a, b)
    text = re.sub(r"[^a-z]+", " ", text)
    return text.split()


def strip_gutenberg(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n(.*?)\n\*\*\* END OF",
                  raw, re.S)
    return m.group(1) if m else raw


def load_gutenberg(path: Path, start_regex: str | None = None):
    """Gutenberg file -> lines of normalised words, optionally from a marker."""
    body = strip_gutenberg(path)
    if start_regex:
        m = re.search(start_regex, body, re.M)
        if not m:
            raise ValueError(f"start marker not found in {path.name}: {start_regex!r}")
        body = body[m.start():]
    lines = []
    for raw_line in body.splitlines():
        words = normalize(raw_line)
        if words:
            lines.append(words)
    return lines


def load_plain(path: Path, start_regex: str | None = None):
    text = path.read_text(encoding="utf-8", errors="replace")
    if start_regex:
        m = re.search(start_regex, text, re.M)
        if not m:
            raise ValueError(f"start marker not found in {path.name}: {start_regex!r}")
        text = text[m.start():]
    lines = []
    for raw_line in text.splitlines():
        words = normalize(raw_line)
        if words:
            lines.append(words)
    return lines


# --------------------------------------------------------------------------
# Sampling
# --------------------------------------------------------------------------
def count(lines) -> int:
    return sum(len(x) for x in lines)


def take_n(lines, n: int):
    """First n words, preserving line structure (last line truncated)."""
    out, got = [], 0
    for ln in lines:
        if got >= n:
            break
        take = ln[: n - got]
        if take:
            out.append(take)
            got += len(take)
    if got < n:
        raise ValueError(f"text too short: {got} < {n}")
    return out


def rewrap(words, lengths):
    """Cut a flat word list into lines with the given (cycled) lengths."""
    out, i, j = [], 0, 0
    while i < len(words):
        ln = lengths[j % len(lengths)]
        out.append(list(words[i:i + ln]))
        i += ln
        j += 1
    return [ln for ln in out if ln]
