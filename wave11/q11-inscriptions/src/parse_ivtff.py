"""Strict, minimal IVTFF reader for ZL3b-n.txt / IT2a-n.txt (Voynich assault, Q11).

Returns loci in file order: page, locus number, prefix char, text class, raw text,
and cleaned word tokens.  No phonetic value is assigned to any sign.
"""
import re

LOCUS_RE = re.compile(r'^<([^.>]+)\.([0-9]+)([a-z]?)(?:,([^>]*))?>\s*(.*)$')
PAGE_RE = re.compile(r'^<([^.>]+)>')


def clean_text(t):
    """Strip IVTFF markup; keep the first reading of [x:y]; drop <%> <$> and @NNN; codes."""
    t = re.sub(r'\[([^\]]*):[^\]]*\]', r'\1', t)   # [x:y] -> x (first = primary)
    t = t.replace('<%>', ' ').replace('<$>', ' ')
    t = re.sub(r'@[0-9]+;', ' ', t)                   # positional/illegible codes
    t = t.replace('{', '').replace('}', '')           # keep uncertain inserted glyphs
    return t


def tokenize(t, join_uncertain=False):
    """Split on word spaces.  '.' certain, ',' uncertain, '-' editorial space.
    With join_uncertain the uncertain comma does not split (sensitivity mode)."""
    t = clean_text(t)
    seps = r'[.\-<>=~!?*+]' if join_uncertain else r'[.,\-<>=~!?*+]'
    toks = re.split(r'\s+|' + seps, t)
    return [w for w in (x.strip() for x in toks) if w]


def read_ivtff(path, join_uncertain=False):
    """Yield dicts for every locus line, in file order."""
    page = None
    out = []
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            line = line.rstrip('\n')
            if not line or line.startswith('#'):
                continue
            m = LOCUS_RE.match(line)
            if m:
                page, locus, letter, typ, raw = m.groups()
                typ = typ or ''
                prefix = typ[0] if typ and typ[0] in '@*+=~!-' else '+'
                klass = typ[1:] if typ and typ[0] in '@*+=~!-' else typ
                out.append(dict(page=page, locus=int(locus), letter=letter or '',
                                prefix=prefix, klass=klass, raw=raw.strip(),
                                words=tokenize(raw, join_uncertain)))
                continue
            m = PAGE_RE.match(line)
            if m and '.' not in m.group(1):
                page = m.group(1)
    return out


def page_loci(loci, page):
    return [l for l in loci if l['page'] == page]


if __name__ == '__main__':
    import sys
    loci = read_ivtff(sys.argv[1])
    pages = sorted({l['page'] for l in loci})
    print(len(loci), 'loci on', len(pages), 'pages')
