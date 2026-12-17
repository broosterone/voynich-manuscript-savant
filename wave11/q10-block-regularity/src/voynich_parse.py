"""Parse IVTFF text lines of f76r paragraph 1 from ZL3b/IT2a/GC2a."""
import re
from pathlib import Path

DATA = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
FILES = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt', 'GC': 'GC2a-n.txt'}
REC = re.compile(r'<(f\d+[rv])\.(\d+),.(\w\w)>\s+(\S+)')


def records(edition):
    path = DATA / FILES[edition]
    for no, line in enumerate(path.read_text(encoding='latin1').splitlines(), 1):
        m = REC.fullmatch(line)
        if not m:
            continue
        page, n, role, raw = m.groups()
        yield dict(page=page, n=int(n), role=role, reading=raw, source_line=no)


def paragraph(edition, page='f76r', upto=38):
    """First `upto` records of the page; split into blocks at L0 marks."""
    recs = [r for r in records(edition) if r['page'] == page][:upto]
    blocks, cur, marks = [], [], []
    for r in recs:
        if r['role'] == 'L0':
            marks.append(r['reading'])
            blocks.append(cur)
            cur = []
        else:
            assert r['role'] == 'P0', r
            cur.append(r)
    blocks.append(cur)
    return blocks, marks


def clean(s):
    s = s.removeprefix('<%>').removesuffix('<$>')
    s = re.sub(r'<!.*?>', '', s)
    return re.sub(r'@\d+;', '?', s)


ATOM = re.compile(r"\[[a-z?:]+\]|[a-z?]")


def atoms(line):
    """EVA atoms of one line, punctuation stripped, alternatives counted once.

    Braces are grouping only; each letter or bracketed alternative inside
    counts as one atom. Characters outside the EVA alphabet (punctuation,
    inline codes) are not counted.
    """
    s = clean(line).replace('{', '').replace('}', '')
    return ATOM.findall(s)


def expand_atom(a):
    return set('abcdefghijklmnopqrstuvwxyz' if '?' in a else a.strip('[]').replace(':', ''))


def words(line, split_commas=False):
    s = clean(line)
    parts = re.split(r'[.,]', s)
    return [p for p in parts if p]


GROUPS = {'ckh': 'K', 'cth': 'T', 'cph': 'P', 'cfh': 'F', 'ch': 'C', 'sh': 'S'}
GROUP_RE = re.compile('c[kptf]h|ch|sh')


def grouped(atom_list):
    return GROUP_RE.sub(lambda m: GROUPS[m.group(0)], ''.join(atom_list))
