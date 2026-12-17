"""IVTFF parsing utilities for B4 label registers.

Adapted read-only from wave3/b3-labels/src/ivtff.py (same cleaning and
tokenisation), with two changes:
  - the locus prefix set is extended from [@+*=] to [@+*=&~] so that
    the &L (astronomical diagram / zodiac nymph) and ~L (inline)
    label loci are not silently dropped;
  - a prefix-mode helper classifies each locus as 'alone' (@ &) or
    'inline' (+ * = ~).

IVTFF conventions handled (IVTFF 2.0):
  - page header:   <f1r>   <! $Q=A $P=A ... >
  - locus line:    <f2r.14,@Lp>    text
  - <! ... >   editorial comment; [a:b] first reading; {a} uncertain
    reading (braces removed); <-> word continues; <%> <$> paragraph
    markers; @nnn; non-Voynich symbol reference; '?' kept.
"""

import re

PAGE_RE = re.compile(r'^<([fF]\d+[rv](?:\d+)?)>')
LOCUS_RE = re.compile(r'^<([fF]\d+[rv](?:\d+)?)\.(\d+),([@+*=&~])([A-Za-z])([A-Za-z0-9]*)>')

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

COMMENT_SECTION_MAP = {
    'herbal': 'herbal',
    'astronomical': 'astronomical',
    'biological': 'balneological',
    'cosmological': 'cosmological',
    'pharmaceutical': 'pharmaceutical',
}

ALONE_PREFIXES = {'@', '&'}
INLINE_PREFIXES = {'+', '*', '=', '~'}


def folio_number(page):
    return int(re.match(r'[fF](\d+)', page).group(1))


def section_by_range(page):
    n = folio_number(page)
    for name, lo, hi in SECTIONS:
        if lo <= n <= hi:
            return name
    return 'other'


def section_from_comment(comments):
    for c in comments:
        c = c.strip().lower()
        for key, val in COMMENT_SECTION_MAP.items():
            if c == key or c.startswith(key + ' ') or c.startswith(key + '/'):
                return val
    return ''


def clean_text(s):
    s = COMMENT_RE.sub('', s)
    s = NONVOYNICH_RE.sub('', s)
    s = ALT_RE.sub(r'\1', s)
    s = s.replace('{', '').replace('}', '')
    s = s.replace('<->', '')
    s = s.replace('<%>', '').replace('<$>', '')
    return s.strip()


def tokenize(s):
    parts = re.split(r'[.,]', s)
    return [p.strip() for p in parts if p.strip()]


def parse_ivtff(path):
    """Return page dicts: {page, comments, loci:[{num,prefix,type,qual,raw,text,tokens}]}."""
    pages = []
    cur = None
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            line = line.rstrip('\n')
            m = PAGE_RE.match(line)
            if m:
                cur = {'page': m.group(1), 'comments': [], 'loci': []}
                pages.append(cur)
                continue
            if cur is None:
                continue
            if line.startswith('#'):
                cur['comments'].append(line[1:].strip())
                continue
            m = LOCUS_RE.match(line)
            if m:
                page, num, prefix, ttype, qual = m.groups()
                raw = line[m.end():].strip()
                cleaned = clean_text(raw)
                cur['loci'].append({
                    'page': page,
                    'num': int(num),
                    'prefix': prefix,
                    'type': ttype,
                    'qual': qual,
                    'raw': raw,
                    'text': cleaned,
                    'tokens': tokenize(cleaned),
                })
    return pages


def label_loci(pages):
    for p in pages:
        for loc in p['loci']:
            if loc['type'] == 'L':
                yield loc


def mode_of(prefix):
    if prefix in ALONE_PREFIXES:
        return 'alone'
    if prefix in INLINE_PREFIXES:
        return 'inline'
    return 'unknown'
