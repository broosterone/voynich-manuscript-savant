"""Minimal IVTFF 2.0 reader: pages in file order, P0 prose lines tokenised.

Token rules (matches the wave3/c4-battery filter):
- <! ... > comments, <%> <$> paragraph marks and @NNN; high-ascii refs removed
- [a:b] -> first reading a ; {xyz} -> xyz
- word separators: '.', ',', '<->', '<~>', whitespace
- token kept if, after apostrophe removal, it matches ^[a-z]{1,20}$ (lowercased)
"""
import re

WORD_SEP = re.compile(r"\s+|\.|,|<->|<~>")
KEEP = re.compile(r"^[a-z]{1,20}$")
PAGE_RE = re.compile(r"^<(f[^>\.]+)>")
LOCUS_RE = re.compile(r"^<f[^>\.]+\.\d+,([@+*=])([A-Za-z])([^>]*)>")


def _strip_markup(s):
    s = re.sub(r"<!.*?>", " ", s)
    s = s.replace("<%>", " ").replace("<$>", " ")
    s = re.sub(r"@[^;\s]*;", " ", s)
    # resolve [a:b] first reading, {..} keep content, innermost first
    for _ in range(6):
        s2 = re.sub(r"\{([^{}]*)\}", r"\1", s)
        s2 = re.sub(r"\[([^\[\]:]*)(?::[^\[\]]*)?\]", r"\1", s2)
        if s2 == s:
            break
        s = s2
    return s


def _tokens(s):
    out = []
    for tok in WORD_SEP.split(s):
        if not tok:
            continue
        tok = tok.replace("'", "").lower()
        if KEEP.match(tok):
            out.append(tok)
    return out


def parse_pages(path, text_type="P", qualifier="0"):
    """Return [(page_id, [tokens per kept line, in file order])] in file order."""
    pages = []
    cur = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if line.startswith("#"):
                continue
            m = PAGE_RE.match(line)
            if m:
                cur = (m.group(1), [])
                pages.append(cur)
                continue
            m = LOCUS_RE.match(line)
            if m and cur is not None:
                _, ttype, qual = m.groups()
                if ttype == text_type and qual == qualifier:
                    toks = _tokens(_strip_markup(line[m.end():]))
                    if toks:
                        cur[1].append(toks)
    return pages
