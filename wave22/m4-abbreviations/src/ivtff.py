# Copied unchanged (2026-12-17) from wave22/m2-template-grammar/src/ivtff.py for a self-contained M4 folder.
"""IVTFF 2.0 parser (subset) for the Voynich assault B1 corpus workstream.

Handles the constructs that occur in ZL3b-n.txt, IT2a-n.txt and GC2a-n.txt:

- Locus lines:  <page.line,meta> text
- Page headers: <page> <! $Q=A $P=A ...>
- Free comments: <! ...>   (removed)
- Paragraph marks: <%> <$> (removed; paragraph boundaries recorded)
- Word spaces (IVTFF spec 6.7): "." confident space, "," uncertain space,
  "<->" / "<~>" drawing element intruding (these imply a word space)
- Uncertain readings: "[a:b]" - first option is the most likely (spec 6.6);
  the primary expansion is used in the token, alternatives are recorded as
  full-token variants
- Ligatures: "{cto}" - contents are kept inline and flagged
- High-ascii glyph references: "@NNN;" - kept as "@NNN" and flagged
- "?" single unreadable character; "???" unknown number of unreadable chars

Source files are only ever opened read-only.
"""

import re

LOCUS_LINE_RE = re.compile(r"^<([^>]+)>[ \t]*(.*)$")
HIGH_ASCII_RE = re.compile(r"@(\d{3});")


def _expand_segment(seg):
    """Expand ligatures and high-ascii references inside one segment.

    Returns (text, flags) where flags is a set of feature names.
    """
    out = []
    flags = set()
    i = 0
    while i < len(seg):
        c = seg[i]
        if c == "{":
            j = seg.find("}", i)
            if j == -1:  # malformed; keep the rest literally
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
    """Split a [...] body on top-level colons (braces protect colons)."""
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
    """Turn one IVTFF transliterated text string into tokens.

    Returns dict with:
      tokens: list of primary token strings
      flags:  list of per-token flag lists
      alts:   list of per-token full-token alternative variants
              (each bracket swapped for a non-primary option, one at a time)
      seps:   separator strings between consecutive tokens
      paragraphs: list of (kind, token_index) for <%> / <$> marks
    """
    tokens = []
    flags = []
    alts = []
    seps = []
    paragraphs = []
    chunks = []   # list of str or ("ALT", [option, ...], flags_set)
    cur_flags = set()

    def flush(sep=None):
        nonlocal chunks, cur_flags
        if not chunks:
            return
        tok = "".join((c[1][0] if isinstance(c, tuple) else c) for c in chunks)
        if tok:
            variants = []
            for k, ch in enumerate(chunks):
                if isinstance(ch, tuple):
                    for opt in ch[1][1:]:
                        variants.append("".join(
                            (opt if j == k else (x[1][0] if isinstance(x, tuple) else x))
                            for j, x in enumerate(chunks)))
            f = set(cur_flags)
            if "?" in tok:
                f.add("qmark")
            if tokens:
                seps.append(sep if sep is not None else ".")
            tokens.append(tok)
            flags.append(sorted(f))
            alts.append(variants)
        chunks = []
        cur_flags = set()

    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == "<":
            j = text.find(">", i)
            if j == -1:
                break  # unterminated comment: ignore remainder
            code = text[i + 1:j]
            i = j + 1
            if code in ("-", "~"):
                flush(sep="<" + code + ">")
            elif code == "%":
                paragraphs.append(("start", len(tokens)))
            elif code == "$":
                paragraphs.append(("end", len(tokens)))
            # free comments and text tags are dropped
            continue
        if c == "." or c == ",":
            flush(sep=c)
            i += 1
            continue
        if c == "[":
            j = text.find("]", i)
            if j == -1:
                j = n - 1
            content = text[i + 1:j]
            i = j + 1
            opts = _split_options(content)
            expanded = []
            for opt in opts:
                exp, f = _expand_segment(opt)
                expanded.append(exp)
                if opt is opts[0]:
                    cur_flags |= f
            chunks.append(("ALT", expanded, set(cur_flags)))
            if len(opts) > 1:
                cur_flags.add("alt")
            continue
        if c == "{":
            j = text.find("}", i)
            if j == -1:
                j = n - 1
            inner = HIGH_ASCII_RE.sub(lambda m: "@" + m.group(1), text[i + 1:j])
            chunks.append(inner)
            cur_flags.add("ligature")
            i = j + 1
            continue
        if c == "@" and HIGH_ASCII_RE.match(text, i):
            m = HIGH_ASCII_RE.match(text, i)
            chunks.append("@" + m.group(1))
            cur_flags.add("high_ascii")
            i = m.end()
            continue
        if c == "?":
            chunks.append("?")
            cur_flags.add("qmark")
            i += 1
            continue
        if c == "'":
            chunks.append("'")
            cur_flags.add("apostrophe")
            i += 1
            continue
        chunks.append(c)
        i += 1
    flush()
    return {
        "tokens": tokens,
        "flags": flags,
        "alts": alts,
        "seps": seps,
        "paragraphs": paragraphs,
    }


def parse_file(path, name, lowercase=True):
    """Parse one IVTFF file into {page: {header, lines: {lineno: record}}}."""
    pages = {}
    order = []
    line_no = 0
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            line_no += 1
            raw = raw.rstrip("\n")
            if not raw or raw.startswith("#"):
                continue
            m = LOCUS_LINE_RE.match(raw)
            if not m:
                continue
            locid, text = m.group(1), m.group(2)
            if locid.startswith("!"):
                continue
            if "." in locid:
                head, meta = (locid.split(",", 1) + [""])[:2]
                page, lineno_s = head.split(".", 1)
                try:
                    lineno = int(lineno_s)
                except ValueError:
                    continue
                if page not in pages:
                    pages[page] = {"header": {}, "lines": {}}
                    order.append(page)
                tk = tokenize_text(text)
                toks = tk["tokens"]
                if lowercase:
                    toks = [t.lower() for t in toks]
                alts = tk["alts"]
                if lowercase:
                    alts = [[a.lower() for a in v] for v in alts]
                pages[page]["lines"][lineno] = {
                    "locus": head,
                    "meta": meta,
                    "raw": text,
                    "tokens": toks,
                    "flags": tk["flags"],
                    "alts": alts,
                    "seps": tk["seps"],
                    "source_line": line_no,
                }
            else:
                page = locid
                tags = dict(re.findall(r"\$([A-Za-z]+)=([^ >]+)", text))
                if page not in pages:
                    pages[page] = {"header": {}, "lines": {}}
                    order.append(page)
                pages[page]["header"].update(tags)
    return {"name": name, "pages": pages, "page_order": order}
