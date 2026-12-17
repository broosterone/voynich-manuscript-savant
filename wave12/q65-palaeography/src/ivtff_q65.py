"""IVTFF parser for Q65, keeping markup events (alt/unc/unknown/comma/gap).

Written for wave12/q65-palaeography. Line-level only; no image or hand data.
"""
import re

# page header: <f1r>  <! $Q=A $P=A ...>
RE_HEADER = re.compile(r'^<([^.>]+)>\s+<!\s*(.*)>\s*$')
# text line: <f1r.1,@P0>  body
RE_TEXT = re.compile(r'^<([^>]+)>\s+(.*)$')
RE_LOCUS = re.compile(r'^([^.]+)\.(\d+),(\S*)$')


def parse_lines(path):
    """Return (meta, lines).

    meta: {page: {field: value}} from page headers.
    lines: list of dicts {page, line, code, body} in file order.
    """
    meta, lines = {}, []
    for raw in open(path, encoding='utf-8'):
        line = raw.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        mh = RE_HEADER.match(line)
        if mh:
            page = mh.group(1)
            fields = dict(re.findall(r'\$(\w+)=(\S+)', mh.group(2)))
            meta.setdefault(page, {}).update(fields)
            continue
        mt = RE_TEXT.match(line)
        if not mt:
            continue
        locus, body = mt.group(1), mt.group(2)
        m2 = RE_LOCUS.match(locus)
        if not m2:
            continue
        if body.startswith('<!'):
            continue
        lines.append({'page': m2.group(1), 'line': int(m2.group(2)),
                      'code': m2.group(3), 'body': body})
    return meta, lines


def extract_events(body):
    """Count markup events in a line body (before cleaning)."""
    ev = {'alt': 0, 'unc': 0, 'unknown': 0, 'uncertain-space': 0, 'gap': 0}
    s = re.sub(r'<!.*?>', ' ', body)          # inline comments are not signs
    ev['alt'] = len(re.findall(r'\[[^\[\]]*\]', s))
    ev['unc'] = len(re.findall(r'\{[^{}]*\}', s))
    ev['unknown'] = s.count('?')
    ev['uncertain-space'] = s.count(',')
    ev['gap'] = s.count('<->')
    return ev


def clean_body(body):
    """Normalise a line body to a token list.

    Rules (pre-registered): comments/paragraph markers/@codes removed;
    [a:b] -> a; braces removed keeping content; apostrophe/hyphen removed;
    comma and <-> become separators; tokens with '?' dropped; only ^[a-z]+$.
    """
    s = re.sub(r'<!.*?>', ' ', body)
    s = s.replace('<%>', ' ').replace('<$>', ' ')
    for _ in range(3):
        s = re.sub(r'\[([^\[\]]*)\]', lambda m: m.group(1).split(':')[0], s)
    s = re.sub(r'@\d+;', ' ', s)
    s = re.sub(r'@\w+;', ' ', s)
    s = s.replace('{', '').replace('}', '')
    s = s.replace('<->', ' ').replace(',', ' ')
    s = s.replace("'", '').replace('-', ' ')
    out = []
    for t in re.split(r'[.\s]+', s):
        if not t or '?' in t:
            continue
        if re.fullmatch(r'[a-z]+', t):
            out.append(t)
    return out


def clean_body_raw(body):
    """Like clean_body but keeps any non-space symbol (for v101).

    Same markup rules; token alphabet is not restricted.
    """
    s = re.sub(r'<!.*?>', ' ', body)
    s = s.replace('<%>', ' ').replace('<$>', ' ')
    for _ in range(3):
        s = re.sub(r'\[([^\[\]]*)\]', lambda m: m.group(1).split(':')[0], s)
    s = re.sub(r'@\d+;', ' ', s)
    s = re.sub(r'@\w+;', ' ', s)
    s = s.replace('{', '').replace('}', '')
    s = s.replace('<->', ' ').replace(',', ' ')
    s = s.replace("'", '')
    out = []
    for t in re.split(r'[.\s]+', s):
        if not t:
            continue
        out.append(t)
    return out


def tokenize_events(body):
    """Tokenise a line body, attaching markup events to the tokens.

    Returns a list of {text, events}. 'uncertain-space' and 'gap' events
    attach to the token that follows them; events of empty tokens are kept.
    """
    s = re.sub(r'<!.*?>', ' ', body)
    s = s.replace('<%>', ' ').replace('<$>', ' ')
    s = re.sub(r'@\d+;', ' ', s)
    s = re.sub(r'@\w+;', ' ', s)
    out, cur, ev, pending = [], [], [], []

    def flush():
        nonlocal cur, ev, pending
        if cur:
            out.append({'text': ''.join(cur), 'events': ev + pending})
            cur, ev, pending = [], [], []
        elif ev:
            out.append({'text': '', 'events': ev + pending})
            ev, pending = [], []

    i = 0
    while i < len(s):
        c = s[i]
        if c in '. \t\n':
            flush()
            i += 1
        elif c == ',':
            flush()
            pending.append('uncertain-space')
            i += 1
        elif s.startswith('<->', i):
            flush()
            pending.append('gap')
            i += 3
        elif c == '[':
            j = s.index(']', i)
            cur.append(s[i + 1:j].split(':')[0])
            ev.append('alt')
            i = j + 1
        elif c == '{':
            j = s.index('}', i)
            cur.append(s[i + 1:j])
            ev.append('unc')
            i = j + 1
        elif c == '?':
            cur.append('?')
            ev.append('unknown')
            i += 1
        elif c == "'":
            i += 1
        elif c == '-':
            flush()
            i += 1
        else:
            cur.append(c)
            i += 1
    flush()
    if pending:
        out.append({'text': '', 'events': pending})
    return out
