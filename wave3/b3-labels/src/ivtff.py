"""IVTFF parsing utilities for the B3 label catalogue.

Parses the ZL (Zandbergen-Landini) and IT (Takahashi) IVTFF
transcriptions of Beinecke MS 408, extracts label loci (locus text
type 'L'), cleans the EVA text according to IVTFF conventions, and
maps pages to the six conventional manuscript sections by folio
range.

IVTFF conventions handled (IVTFF 2.0, as used in the file headers):
  - page header:   <f1r>   <! $Q=A $P=A ... $L=A ...>
  - locus line:    <f2r.14,@Lp>    text
    The field after the comma is [@+*=] + text type + qualifier.
    Text types: P paragraph, L label, R radial, C circular, T all text.
    Prefixes: @ start of locus, + continuation, * and = paragraph
    start/end markers.
  - <! ... >   editorial comment, not manuscript text
  - [a:b]      alternative reading; the first form is the one used here
  - {a}        uncertain reading; braces removed, content kept
  - <->        word continues on the next line
  - <%> <$>    paragraph start/end markers
  - @nnn;      reference to a non-Voynich symbol
  - ?          illegible/uncertain character: kept in the token so it
               cannot spuriously match a certain reading
  - ',' and '.' separate words in ZL and IT
"""

import re

PAGE_RE = re.compile(r'^<([fF]\d+[rv](?:\d+)?)>')
LOCUS_RE = re.compile(r'^<([fF]\d+[rv](?:\d+)?)\.(\d+),([@+*=])([A-Za-z])([A-Za-z0-9]*)>')

COMMENT_RE = re.compile(r'<!.*?>')
NONVOYNICH_RE = re.compile(r'@\d+;')
ALT_RE = re.compile(r'\[([^:\]]*):[^\]]*\]')

# Conventional section boundaries by folio number (voynich.nu / Wikipedia
# description of the six sections; folios are 1..116 with gaps).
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


def folio_number(page):
    return int(re.match(r'[fF](\d+)', page).group(1))


def section_by_range(page):
    n = folio_number(page)
    for name, lo, hi in SECTIONS:
        if lo <= n <= hi:
            return name
    return 'other'


def section_from_comment(comments):
    """Best-effort section from the '# herbal' style comments.

    Returns '' when no clear illustration-section comment is present.
    'text only' comments are ambiguous (f85r1 says text only but lies in
    the cosmological range), so they are not mapped here.
    """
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
    """Yield page dicts: {page, comments, loci:[{num,prefix,type,qual,raw,text,tokens}]}."""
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
    """All loci whose text type is L (label), any qualifier."""
    for p in pages:
        for loc in p['loci']:
            if loc['type'] == 'L':
                yield loc


def describe(pages):
    """Page-level metadata rows."""
    rows = []
    for p in pages:
        rows.append({
            'page': p['page'],
            'folio': folio_number(p['page']),
            'section_range': section_by_range(p['page']),
            'section_comment': section_from_comment(p['comments']),
            'comments': ' | '.join(p['comments']),
        })
    return rows
