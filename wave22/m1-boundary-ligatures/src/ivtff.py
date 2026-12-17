"""IVTFF 2.0 subset parser - same conventions as wave1/b1-corpus/src/ivtff.py.

Handles the constructs that occur in ZL3b-n.txt, IT2a-n.txt and GC2a-n.txt:
locus lines <page.line,meta> text; page headers; free comments <! ...>;
paragraph marks <%> <$>; word separators "." and "," (and <->/<~> elements);
uncertain readings [a:b] (first option used); ligatures {...} kept inline;
high-ascii glyph references @NNN; "?" unreadable characters.

Files are only ever opened read-only.
"""
import re

LOCUS_LINE_RE = re.compile(r"^<([^>]+)>[ \t]*(.*)$")
HIGH_ASCII_RE = re.compile(r"@(\d{3});")


def _expand_segment(seg):
    out = []
    flags = set()
    i = 0
    while i < len(seg):
        c = seg[i]
        if c == "{":
            j = seg.find("}", i)
            if j == -1:
                out.append(seg[i + 1:])
                flags.add("ligature")
                break
            inner = HIGH_ASCII_RE.sub(lambda m: "@" + m.group(1), seg[i + 1:j])
            out.append(inner)
            flags.add("ligature")
            i = j + 1
        elif c == "@" and HIGH_ASCII_RE.match(seg, i):
            m = HIGH_ASCII_RE.match(seg, i)
            out.append("@" + m.group(1))
            flags.add("high_ascii")
            i = m.end()
        elif c == "?":
            out.append(c)
            flags.add("qmark")
            i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out), flags


def _split_options(content):
    opts = []
    cur = []
    depth = 0
    for c in content:
        if c == "{":
            depth += 1
        elif c == "}":
            depth = max(0, depth - 1)
        if c == ":" and depth == 0:
            opts.append("".join(cur))
            cur = []
        else:
            cur.append(c)
    opts.append("".join(cur))
    return opts


def tokenize_text(text):
    """IVTFF text -> tokens (list of str). Same conventions as b1."""
    tokens = []
    chunks = []

    def flush():
        nonlocal chunks
        tok = "".join((c[1][0] if isinstance(c, tuple) else c) for c in chunks)
        if tok:
            tokens.append(tok)
        chunks = []

    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == "<":
            j = text.find(">", i)
            if j == -1:
                break
            code = text[i + 1:j]
            i = j + 1
            if code in ("-", "~"):
                flush()
            continue
        if c in ".,":
            flush()
            i += 1
            continue
        if c == "[":
            j = text.find("]", i)
            if j == -1:
                j = n - 1
            opts = _split_options(text[i + 1:j])
            expanded = [_expand_segment(opt)[0] for opt in opts]
            chunks.append(("ALT", expanded))
            i = j + 1
            continue
        if c == "{":
            j = text.find("}", i)
            if j == -1:
                j = n - 1
            inner = HIGH_ASCII_RE.sub(lambda m: "@" + m.group(1), text[i + 1:j])
            chunks.append(inner)
            i = j + 1
            continue
        if c == "@" and HIGH_ASCII_RE.match(text, i):
            m = HIGH_ASCII_RE.match(text, i)
            chunks.append("@" + m.group(1))
            i = m.end()
            continue
        chunks.append(c)
        i += 1
    flush()
    return tokens


def parse_file(path, lowercase=True):
    """Parse one IVTFF file -> list of (locus, tokens) in file order."""
    out = []
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw or raw.startswith("#"):
                continue
            m = LOCUS_LINE_RE.match(raw)
            if not m:
                continue
            locid, text = m.group(1), m.group(2)
            if locid.startswith("!"):
                continue
            if "." not in locid:
                continue
            head = locid.split(",", 1)[0]
            toks = tokenize_text(text)
            if lowercase:
                toks = [t.lower() for t in toks]
            out.append((head, toks))
    return out
