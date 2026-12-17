"""IVTFF reader for the pinned ZL3b/IT2a files.

Adapted from alxbouchard/voynich-research research/2026-12-15-le-debut-du-cercle/corpus.py
(fetched copy in data/codex-src/corpus.py). Paths point at the shared read-only
transcriptions; the two digests are the ones pinned by the Codex study.
"""
from pathlib import Path
import hashlib
import re
from dataclasses import dataclass

SHARED = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
EDITIONS = {'ZL': SHARED / 'ZL3b-n.txt', 'IT': SHARED / 'IT2a-n.txt'}
DIGESTS = {
    EDITIONS['ZL']: 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    EDITIONS['IT']: '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
}
DRAW = '|'
CLEAN = re.compile('[a-z]+')
META = re.compile(r'^<(f\w+)>')
LOCUS = re.compile(r'^<((f\w+)\.\d+),.(\w\w)>\s*(.*)$')


def check_inputs():
    for path, digest in DIGESTS.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Expected a different file: ' + str(path))


@dataclass(frozen=True)
class Line:
    name: str
    page: str
    sheet: str
    hand: str
    kind: str
    text: str
    initial: bool
    line_num: int

    def fields(self, split=False):
        return fields(self.text, split)


def fields(text, split=False):
    text = re.sub(r'<![^>]*>|<@[^>]*>|<%>|<\$>', '', text)
    text = text.replace('{', '').replace('}', '')
    text = re.sub(r'<[-~]>', '.|.', text)
    text = text.replace(',', '.' if split else '')
    if re.search(r'[<>\s/]|\[[^]]*[.][^]]*\]', text):
        raise ValueError('Unexpected markup: ' + text)
    return tuple(x for x in text.split('.') if x)


def corpus(edition, mode):
    """'prose' skips all C readings. 'ring' skips non-circular lines."""
    assert mode in {'prose', 'ring'}
    lines = {}
    with EDITIONS[edition].open(encoding='utf-8-sig') as fp:
        for num, raw in enumerate(fp, 1):
            raw = raw.strip()
            if not raw or raw.startswith('#'):
                continue
            match = META.match(raw)
            if match:
                page = match[1]
                info = dict(re.findall(r'\$(.)=(\S)', raw))
                sheet = info['Q'] + info['B']
                hand = info.get('H', '@')
                continue
            loc = LOCUS.match(raw)
            if not loc or loc[2] != page or raw.endswith('/'):
                raise ValueError('Unexpected line at %d' % num)
            if not loc[3].startswith({'prose': 'P', 'ring': 'C'}[mode]):
                continue
            if loc[1] in lines:
                raise ValueError('Duplicate locus ' + loc[1])
            lines[loc[1]] = Line(loc[1], page, sheet, hand, loc[3], loc[4],
                                '<%>' in loc[4], num)
    return lines


def extremities(raw):
    """A single missing/uncertain group blocks both incident edges."""
    return raw[0] + raw[-1] if CLEAN.fullmatch(raw) else None
