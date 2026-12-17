"""Minimal IVTFF parser for Q50 (okchdy inventory).

Same conventions as wave3/b3-labels/src/ivtff.py, extended page-name
regex to accept the Rosette foldout page 'fRos'. Read-only inputs.
"""
import re

PAGE_RE = re.compile(r'^<([fF](?:\d+[rv](?:\d+)?|[Rr]os))>')
LOCUS_RE = re.compile(r'^<([fF](?:\d+[rv](?:\d+)?|[Rr]os))\.(\d+),([@+*=])([A-Za-z])([A-Za-z0-9]*)>')
COMMENT_RE = re.compile(r'<!.*?>')
NONVOYNICH_RE = re.compile(r'@\d+;')
ALT_RE = re.compile(r'\[([^:\]]*):[^\]]*\]')

SECTIONS = [
    ('herbal', 1, 66),
    ('astronomical', 67, 73),
    ('balneological', 75, 84),
    ('cosmological', 85, 86),
    ('pharmaceutical', 87, 102),
    ('text', 103, 116),
]


def section(page):
    if page.lower().startswith('fros'):
        return 'rosette'
    m = re.match(r'[fF](\d+)', page)
    n = int(m.group(1))
    for name, lo, hi in SECTIONS:
        if lo <= n <= hi:
            return name
    return 'other'


def clean_text(s):
    s = COMMENT_RE.sub('', s)
    s = NONVOYNICH_RE.sub('', s)
    s = ALT_RE.sub(r'\1', s)
    s = s.replace('{', '').replace('}', '')
    s = s.replace('<->', '').replace('<%>', '').replace('<$>', '').replace('<~>', '')
    return s.strip()


def tokenize(s):
    return [p.strip() for p in re.split(r'[.,]', s) if p.strip()]


def parse(path):
    """Return list of locus dicts with page, num, prefix, type, qual, tokens, raw."""
    out = []
    cur_page = None
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            line = line.rstrip('\n')
            m = PAGE_RE.match(line)
            if m:
                cur_page = m.group(1)
                continue
            if cur_page is None:
                continue
            m = LOCUS_RE.match(line)
            if not m:
                continue
            page, num, prefix, ttype, qual = m.groups()
            raw = line[m.end():].strip()
            text = clean_text(raw)
            out.append({
                'page': page, 'num': int(num), 'prefix': prefix,
                'type': ttype, 'qual': qual, 'raw': raw,
                'text': text, 'tokens': tokenize(text),
                'section': section(page),
                'locus': f'{page}.{int(num)}',
            })
    return out
