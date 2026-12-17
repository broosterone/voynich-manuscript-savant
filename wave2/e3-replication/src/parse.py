"""Parse a Voynich IVTFF transcription into page -> P0 lines + Currier labels.

Reuses the IVTFF tokenizer of the B1 corpus workstream (src/ivtff.py,
sha256 225e44248ee69887c28bad2bb1824bb19d763a9b790288f2154e5dd0d5aa357e).
Only reads the shared transcription files.
"""
import re

from ivtff import tokenize_text

LOCUS_RE = re.compile(r"^<([^>]+)>[ \t]*(.*)$")
CURRIER_RE = re.compile(r"currier'?s?[ \t]+language[ \t]+([AB])", re.IGNORECASE)


def parse(path):
    """Return {'pages': {page: {'currier': 'A'|'B'|None, 'lines': [(lineno, meta, tokens)]}},
    'order': [page, ...]} for the given IVTFF file."""
    pages = {}
    order = []
    current = None
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw:
                continue
            if raw.startswith("#"):
                m = CURRIER_RE.search(raw)
                if m and current is not None and pages[current]["currier"] is None:
                    pages[current]["currier"] = m.group(1).upper()
                continue
            m = LOCUS_RE.match(raw)
            if not m:
                continue
            locid, text = m.group(1), m.group(2)
            if "." not in locid:
                current = locid
                if current not in pages:
                    pages[current] = {"currier": None, "lines": []}
                    order.append(current)
                continue
            head, meta = (locid.split(",", 1) + [""])[:2]
            page, lineno_s = head.split(".", 1)
            try:
                lineno = int(lineno_s)
            except ValueError:
                continue
            if page not in pages:
                pages[page] = {"currier": None, "lines": []}
                order.append(page)
            tk = tokenize_text(text)
            tokens = [t.lower() for t in tk["tokens"]]
            if tokens:
                kinds = {k for k, _ in tk["paragraphs"]}
                pages[page]["lines"].append((lineno, meta, tokens,
                                             "start" in kinds, "end" in kinds))
    for p in pages.values():
        p["lines"].sort(key=lambda x: x[0])
    return {"pages": pages, "order": order}


def p0_lines(page_data):
    """Yield (lineno, meta, tokens) for P0 (prose) lines only."""
    for rec in page_data["lines"]:
        lineno, meta, tokens = rec[0], rec[1], rec[2]
        ptype = meta[1:] if meta else ""
        if ptype == "P0":
            yield lineno, meta, tokens


def p0_records(page_data):
    """Yield (lineno, meta, tokens, para_start, para_end) for P0 lines."""
    for rec in page_data["lines"]:
        lineno, meta, tokens = rec[0], rec[1], rec[2]
        ptype = meta[1:] if meta else ""
        if ptype == "P0":
            yield rec


def currier_of(meta):
    """Paragraph-continuation test used for across-line pairs: '+' or '=' continue."""
    return meta[:1] in ("+", "=")
