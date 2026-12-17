"""Align IT and ZL lines by identical character sequences; separators are typed."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

LINE_RE = re.compile(r'^<(f\d+[rv]\d?\.\d+),[^>]+>\s+(.*)$')


def clean_line(text):
    """Return (chars, seps, flags).

    seps: dict position -> separator character ('.' ',' '-' '='), the position
    being between chars[position-1] and chars[position].
    flags: set of positions touched by an uncertainty marker ('?' or '[...]').
    """
    text = re.sub(r'<!.*?;>', '', text)
    text = text.replace('<%>', '').replace('<$>', '')
    text = text.replace('<->', '.')
    chars, seps, flags = [], {}, set()
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == '[':
            j = text.index(']', i)
            first = text[i + 1:j].split(':')[0]
            start = len(chars)
            for c in first:
                if c.isalpha():
                    chars.append(c)
            flags.update(range(start + 1, len(chars) + 1))
            i = j + 1
            continue
        if ch in '{}':
            i += 1
            continue
        if ch == '?':
            if chars:
                flags.add(len(chars))
            i += 1
            continue
        if ch.isalpha():
            chars.append(ch)
        elif ch in '.,-=':
            seps[len(chars)] = ch
        i += 1
    return ''.join(chars), seps, flags


def read_lines(path):
    out = []
    for line in path.read_text(encoding='latin-1').splitlines():
        m = LINE_RE.match(line.rstrip())
        if not m:
            continue
        chars, seps, flags = clean_line(m.group(2))
        if not chars:
            continue
        out.append((m.group(1), chars, seps, flags))
    return out


if __name__ == '__main__':
    it = read_lines(DATA / 'IT2a-n.txt')
    zl = read_lines(DATA / 'ZL3b-n.txt')
    print('IT lines', len(it), 'ZL lines', len(zl))
