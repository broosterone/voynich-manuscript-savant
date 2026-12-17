import re

def clean_text(body):
    """Clean an IVTFF EVA text body into plain EVA words.
    Rules (pre-registered):
      - <! ... > inline comments removed
      - <%> and <$> paragraph markers removed
      - [a:b] alternatives -> first reading a
      - {xyz} uncertain readings -> inner xyz kept
      - @nnn; code markers removed
      - <-> and ',' act as word separators
      - apostrophe removed
      - tokens containing '?' dropped
      - only [a-z]+ tokens kept
    Returns list of tokens.
    """
    s = body
    s = re.sub(r'<!.*?>', ' ', s)
    s = s.replace('<%>', ' ').replace('<$>', ' ')
    # bracket alternatives, innermost first; non-nested in practice
    for _ in range(3):
        s = re.sub(r'\[([^\[\]]*)\]', lambda m: m.group(1).split(':')[0], s)
    s = re.sub(r'@\d+;', ' ', s)
    s = re.sub(r'@\w+;', ' ', s)
    s = s.replace('{', '').replace('}', '')
    s = s.replace('<->', ' ').replace(',', ' ')
    s = s.replace("'", '')
    s = s.replace('-', ' ')
    toks = []
    for t in re.split(r'[.\s]+', s):
        if not t or '?' in t:
            continue
        if re.fullmatch(r'[a-z]+', t):
            toks.append(t)
    return toks

def parse(path):
    """Parse IVTFF file.
    Returns (meta, pages): meta[page] = dict of header fields;
    pages[page] = list of (line_locus, locus_code, body) for text lines.
    """
    meta, pages = {}, {}
    cur = None
    for raw in open(path, encoding='utf-8'):
        line = raw.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        mh = re.match(r'^<([^.>]+)>\s+<!\s*(.*)>\s*$', line)
        if mh:
            cur = mh.group(1)
            fields = dict(re.findall(r'\$(\w+)=(\S+)', mh.group(2)))
            meta.setdefault(cur, {}).update(fields)
            pages.setdefault(cur, [])
            continue
        mt = re.match(r'^<([^>]+)>\s+(.*)$', line)
        if not mt:
            continue
        locus, body = mt.group(1), mt.group(2)
        m2 = re.match(r'^([^.]+)\.(\d+),(\S*)$', locus)
        if not m2:
            continue
        page = m2.group(1)
        code = m2.group(3)
        if body.startswith('<!'):
            continue
        pages.setdefault(page, []).append((locus, code, body))
        meta.setdefault(page, {})
    return meta, pages

def page_tokens(pages, locus_kind='P'):
    """Return {page: [tokens]} using only loci whose code ends with locus_kind
    (e.g. 'P' for paragraph text). Codes look like '+P0', '@P0', '=Pt', '*P0'."""
    out = {}
    for page, lines in pages.items():
        toks = []
        for locus, code, body in lines:
            kind = code[1] if len(code) > 1 and code[0] in '@+=*&~' else code[:1]
            if kind != locus_kind:
                continue
            toks.extend(clean_text(body))
        out[page] = toks
    return out
