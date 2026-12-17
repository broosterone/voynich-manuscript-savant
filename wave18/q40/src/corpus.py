"""Corpus preparation for Q40 (pre-registration: ../PRE-REGISTRATION.md).

Reads the shared IVTFF transliterations read-only and builds, per corpus:
- segments: maximal runs of prose (P0) tokens, never crossing a page, a
  paragraph boundary or a drawing interruption;
- rows: the visible lines inside those segments (for the strict T1b).

Glyphs: greedy EVA longest match (cth ckh cph cfh ch sh), lowercased.
Tokens: apostrophes removed, kept only if ^[a-z]+$; tokens carrying
@ ? < > digits or high-ascii are dropped and recorded as FREE positions.
"""
import re
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ivtff  # read-only copy of wave2/b6-line-grammar/src/ivtff.py

MULTI = ["cth", "ckh", "cph", "cfh", "ch", "sh"]
DRAWING_SEPS = {"<->", "<~>"}


def glyphs(token):
    """Greedy EVA longest match. A list of glyphs is returned unchanged."""
    if isinstance(token, list):
        return token
    out = []
    i = 0
    n = len(token)
    while i < n:
        for g in MULTI:
            if token.startswith(g, i):
                out.append(g)
                i += len(g)
                break
        else:
            out.append(token[i])
            i += 1
    return out


def clean_token(tok):
    """Return (token_clean, is_free)."""
    t = tok.replace("'", "")
    if not t:
        return None, True
    if re.fullmatch(r"[a-z]+", t):
        return t, False
    return None, True


def is_prose(meta):
    return "P0" in meta


def parse_corpus(path, name):
    doc = ivtff.parse_file(path, name)
    segments = []

    for page in doc["page_order"]:
        pg = doc["pages"][page]
        hand = pg["header"].get("H", "?")
        lang = pg["header"].get("L", "?")
        cur = {"page": page, "hand": hand, "lang": lang,
               "tokens": [], "rows": []}

        def flush():
            if cur["tokens"]:
                segments.append({"page": cur["page"], "hand": cur["hand"],
                                 "lang": cur["lang"], "tokens": cur["tokens"],
                                 "rows": cur["rows"]})
            cur["tokens"] = []
            cur["rows"] = []

        prev_line = None
        for lineno in sorted(pg["lines"]):
            rec = pg["lines"][lineno]
            meta = rec["meta"]
            if not is_prose(meta):
                flush()
                prev_line = None
                continue
            if prev_line is not None and lineno != prev_line + 1:
                flush()
            if meta.startswith("@"):
                flush()
            # paragraph marks inside the line (<%> start, <$> end)
            events = {}
            for kind, idx in ivtff.tokenize_text(rec["raw"])["paragraphs"]:
                events.setdefault(idx, []).append(kind)
            row_start = len(cur["tokens"])
            seps = rec["seps"]
            for i, tok in enumerate(rec["tokens"]):
                for kind in events.get(i, []):
                    if kind == "start":
                        flush()
                        row_start = len(cur["tokens"])
                    else:  # end
                        if len(cur["tokens"]) > row_start:
                            cur["rows"].append([row_start, len(cur["tokens"])])
                        flush()
                        row_start = len(cur["tokens"])
                if i > 0 and i - 1 < len(seps) and seps[i - 1] in DRAWING_SEPS:
                    if len(cur["tokens"]) > row_start:
                        cur["rows"].append([row_start, len(cur["tokens"])])
                    flush()
                    row_start = len(cur["tokens"])
                ct, _free = clean_token(tok)
                cur["tokens"].append(ct)   # None = FREE position
            for kind in events.get(len(rec["tokens"]), []):
                if len(cur["tokens"]) > row_start:
                    cur["rows"].append([row_start, len(cur["tokens"])])
                flush()
                row_start = len(cur["tokens"])
            if len(cur["tokens"]) > row_start:
                cur["rows"].append([row_start, len(cur["tokens"])])
            prev_line = lineno
            if meta.startswith("="):
                flush()
                prev_line = None
        flush()
        flush()  # page boundary
    return segments


def load_zl(root):
    return parse_corpus(os.path.join(root, "ZL3b-n.txt"), "ZL")


def load_it(root):
    return parse_corpus(os.path.join(root, "IT2a-n.txt"), "IT")


def load_latin(path):
    """Latin prose: one segment per line of the Gutenberg text."""
    segments = []
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            words = re.findall(r"[a-z]+", line.lower())
            if words:
                segments.append({"page": "G", "hand": "-", "tokens": words,
                                 "rows": [[0, len(words)]]})
    return segments


def summarize(segments):
    n_tok = sum(len(s["tokens"]) for s in segments)
    n_rows = sum(len(s["rows"]) for s in segments)
    n_free = sum(1 for s in segments for t in s["tokens"] if t is None)
    return {"segments": len(segments), "tokens": n_tok, "rows": n_rows,
            "free": n_free}
