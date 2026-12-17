"""Corpus loading for M4.  Read-only access to project and shared files."""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parents[2]
WS = Path("/home/one/.openclaw/workspace")
SHARED = WS / "tmp" / "voynich-2026-12-16"

sys.path.insert(0, str(HERE))
import ivtff  # noqa: E402

MULTI = ("cth", "ckh", "cph", "cfh", "ch", "sh")
BAD_CHARS = set("@?<>0123456789")


def split_glyphs(word: str):
    """Greedy longest-match EVA glyph split."""
    out, i = [], 0
    while i < len(word):
        for m in MULTI:
            if word.startswith(m, i):
                out.append(m)
                i += len(m)
                break
        else:
            out.append(word[i])
            i += 1
    return out


# ---------------------------------------------------------------------------
# Latin
# ---------------------------------------------------------------------------
def load_caesar():
    """wave2/e1-bounds/data/latin_pg218.txt - the E1 Latin reference corpus."""
    path = PROJ / "wave2" / "e1-bounds" / "data" / "latin_pg218.txt"
    lines = []
    for ln in open(path, encoding="utf-8", errors="replace"):
        toks = re.findall(r"[a-z]+", ln.lower())
        if toks:
            lines.append(toks)
    return lines


FOLD = {"ß": "ss", "æ": "ae", "œ": "oe", "ø": "o", "đ": "d", "ð": "d",
        "þ": "th", "ł": "l", "ı": "i", "ŋ": "n", "ĳ": "ij"}


def _normalise(text: str):
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    for a, b in FOLD.items():
        text = text.replace(a, b)
    return re.sub(r"[^a-z]+", " ", text).split()


def load_augustine():
    """Gutenberg 33849 (Confessiones), cleaned as in wave12/p-historical-nulls."""
    path = PROJ / "wave12" / "p-historical-nulls" / "data" / "raw" / "gutenberg" / "pg33849.txt"
    raw = path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n(.*?)\n\*\*\* END OF", raw, re.S)
    body = m.group(1) if m else raw
    m = re.search(r"^LIBER PRIMUS\.$", body, re.M)
    if m:
        body = body[m.start():]
    lines = []
    for ln in body.splitlines():
        words = _normalise(ln)
        if words:
            lines.append(words)
    return lines


# ---------------------------------------------------------------------------
# Voynich and generators
# ---------------------------------------------------------------------------
def load_zl():
    """ZL3b-n.txt -> lines of EVA glyph lists (all text loci, as in E1)."""
    doc = ivtff.parse_file(str(SHARED / "ZL3b-n.txt"), "ZL")
    lines = []
    for page in doc["page_order"]:
        rec = doc["pages"][page]
        for lineno in sorted(rec["lines"]):
            entry = rec["lines"][lineno]
            toks = []
            for tok in entry["tokens"]:
                tok = tok.lower()
                if not tok or any(c in BAD_CHARS for c in tok):
                    continue
                g = split_glyphs(tok)
                if g:
                    toks.append(g)
            if toks:
                lines.append(toks)
    return lines


def load_timm():
    """wave2/e1-bounds/data/timm_selfcitation.txt -> lines of single-char units."""
    path = PROJ / "wave2" / "e1-bounds" / "data" / "timm_selfcitation.txt"
    lines = []
    for ln in open(path, encoding="utf-8", errors="replace"):
        toks = [t for t in ln.split() if t]
        if toks:
            lines.append([[c for c in t] for t in toks])
    return lines


def to_units(lines):
    """Latin words (strings) -> glyph lists of single letters."""
    return [[[c for c in w] for w in line] for line in lines]
