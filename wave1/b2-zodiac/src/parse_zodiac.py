#!/usr/bin/env python3
"""Parse the zodiac section (f70v2-f73v) of an IVTFF EVA transcription into tokens.

Output CSV columns: page, locus, tag, clock_min, token_raw, token_norm
"""
import re, csv, sys, os

PAGE_RE = re.compile(r'^<([a-z0-9]+)(?:\.([0-9]+))?(?:,([=+*&@]?[A-Za-z0-9]+))?>')
CLOCK_RE = re.compile(r'<!(\d{1,2}):(\d{2})')
ANN_RE = re.compile(r'<![^>]*>')
ANGLE_RE = re.compile(r'<[^>]*>')
CODE_RE = re.compile(r'@[0-9]+;')
ALT_RE = re.compile(r'\[([^:\]]+)(?::([^\]]*))?\]')
BRACE_RE = re.compile(r'\{([^}]*)\}')

def clean(word):
    w = CODE_RE.sub('', word)
    w = ALT_RE.sub(lambda m: m.group(1), w)
    w = BRACE_RE.sub(lambda m: m.group(1), w)
    w = w.replace('<->', '.')
    return w

def parse(path, out_csv):
    rows = []
    page = locus = tag = None
    clock = ''
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            line = line.rstrip('\n')
            if not line.strip():
                continue
            if line.startswith('#'):
                continue
            m = PAGE_RE.match(line)
            if not m:
                continue
            page = m.group(1)
            if m.group(2) is None:
                # page header line
                locus = None; tag = None; clock = ''
                continue
            locus = m.group(2)
            tag = m.group(3) or ''
            rest = line[m.end():]
            cm = CLOCK_RE.search(rest)
            clock = ''
            if cm:
                hh, mm = int(cm.group(1)), int(cm.group(2))
                clock = hh * 60 + mm
            rest = ANN_RE.sub(' ', rest)
            rest = ANGLE_RE.sub(' ', rest)
            # split tokens on EVA word separators
            for raw in re.split(r'[.,\s]+', rest):
                if not raw:
                    continue
                w = clean(raw)
                for part in re.split(r'[.,\s]+', w):
                    if not part:
                        continue
                    norm = part.lower()
                    if re.search(r'[?!@0-9]', norm):
                        continue
                    rows.append([page, locus, tag, clock, raw, norm])
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    with open(out_csv, 'w', newline='', encoding='utf-8') as fh:
        wr = csv.writer(fh)
        wr.writerow(['page','locus','tag','clock_min','token_raw','token_norm'])
        wr.writerows(rows)
    print(f'{path}: {len(rows)} tokens -> {out_csv}')

if __name__ == '__main__':
    parse(sys.argv[1], sys.argv[2])
