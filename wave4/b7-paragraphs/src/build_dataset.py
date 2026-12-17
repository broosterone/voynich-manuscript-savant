"""Build the B7 paragraph dataset from ZL and IT.

Outputs (in ../data/):
  paragraphs_<TP>.jsonl : one record per paragraph (from <%> ... <$> pairs)
  lines_<TP>.jsonl      : one record per P-type line inside a paragraph span
  build_summary.json    : counts and section/language tables

Rules are fixed in ../PRE-REGISTRATION.md.
"""
import json
import re
import sys
import collections
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ivtff

SHARED = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
OUT = Path(__file__).resolve().parent.parent / 'data'
PREFIX = set('@+*=&~!/')
CLEAN = re.compile(r'[a-z]+')

def meta_type(meta):
    i = 0
    while i < len(meta) and meta[i] in PREFIX:
        i += 1
    t = meta[i] if i < len(meta) else '?'
    return t

def page_comments(path):
    """Comments that appear before the first locus line of each page."""
    comments = collections.defaultdict(list)
    page = None
    open_for_comments = False
    with open(path, encoding='utf-8') as fh:
        for raw in fh:
            raw = raw.rstrip('\n')
            if not raw:
                continue
            m = re.match(r'^<([^>]+)>', raw)
            if m:
                locid = m.group(1)
                if '.' in locid:
                    open_for_comments = False
                else:
                    page = locid
                    open_for_comments = True
                continue
            if open_for_comments and raw.startswith('#') and page is not None:
                comments[page].append(raw.lstrip('#').strip())
    return comments

def classify_section(page, header, comments):
    text = ' '.join(comments).lower()
    if header.get('X') == 'M':
        return 'zodiac'
    if 'herbal' in text:
        return 'herbal'
    if 'pharmaceutical' in text:
        return 'pharmaceutical'
    if 'astronomical' in text or 'cosmological' in text:
        return 'astronomical'
    if 'biological' in text:
        return 'biological'
    if 'text only' in text:
        return 'text-only'
    return 'other'

def currier_language(header, comments):
    for c in comments:
        m = re.search(r"currier'?s?\s+language\s+([AB])", c, re.I)
        if m:
            return m.group(1)
    v = header.get('L')
    return v if v in ('A', 'B') else '?'

def clean(tokens):
    out = []
    for t in tokens:
        t = t.lower()
        if CLEAN.fullmatch(t):
            out.append(t)
    return out

def build(tp, fn, section_map=None):
    doc = ivtff.parse_file(str(SHARED / fn), tp)
    comments = page_comments(SHARED / fn)
    section_map = section_map or {}
    paragraphs, lines = [], []
    for page in doc['page_order']:
        header = doc['pages'][page]['header']
        cs = comments.get(page, [])
        section = section_map.get(page) or classify_section(page, header, cs)
        lang = currier_language(header, cs)
        state = None
        for lineno, rec in sorted(doc['pages'][page]['lines'].items()):
            raw = rec['raw']
            ltype = meta_type(rec['meta'])
            toks = clean(rec['tokens'])
            if '<%>' in raw:
                state = {'start': lineno, 'lines': []}
            if state is not None and ltype == 'P':
                state['lines'].append({'line': lineno, 'meta': rec['meta'], 'tokens': toks})
                lines.append({'page': page, 'line': lineno, 'meta': rec['meta'],
                              'tokens': toks, 'section': section, 'lang': lang})
            if '<$>' in raw:
                if state is None:
                    raise SystemExit(f'unbalanced paragraph end at {page}.{lineno}')
                words = [w for ln in state['lines'] for w in ln['tokens']]
                paragraphs.append({
                    'id': f"{tp}:{page}:{state['start']}-{lineno}",
                    'tp': tp, 'page': page, 'start': state['start'], 'end': lineno,
                    'section': section, 'lang': lang,
                    'n_lines': len(state['lines']),
                    'n_words': len(words),
                    'lines': [ln['tokens'] for ln in state['lines']],
                    'words': words,
                })
                state = None
    OUT.mkdir(exist_ok=True)
    with open(OUT / f'paragraphs_{tp.lower()}.jsonl', 'w') as fh:
        for p in paragraphs:
            fh.write(json.dumps(p) + '\n')
    with open(OUT / f'lines_{tp.lower()}.jsonl', 'w') as fh:
        for l in lines:
            fh.write(json.dumps(l) + '\n')
    summ = {
        'tp': tp, 'file': fn, 'paragraphs': len(paragraphs),
        'lines_in_spans': len(lines),
        'words': sum(p['n_words'] for p in paragraphs),
        'paragraphs_with_words': sum(1 for p in paragraphs if p['n_words']),
        'paragraphs_without_words': sum(1 for p in paragraphs if not p['n_words']),
        'sections': dict(collections.Counter(p['section'] for p in paragraphs)),
        'languages': dict(collections.Counter(p['lang'] for p in paragraphs)),
        'mean_lines': sum(p['n_lines'] for p in paragraphs) / len(paragraphs),
        'mean_words': sum(p['n_words'] for p in paragraphs) / len(paragraphs),
    }
    print(tp, json.dumps(summ, indent=1))
    return summ

if __name__ == '__main__':
    zl = build('ZL', 'ZL3b-n.txt')
    with open(OUT / 'paragraphs_zl.jsonl') as fh:
        smap = {}
        for line in fh:
            p = json.loads(line)
            smap.setdefault(p['page'], p['section'])
    it = build('IT', 'IT2a-n.txt', section_map=smap)
    s = {'ZL': zl, 'IT': it}
    with open(OUT / 'build_summary.json', 'w') as fh:
        json.dump(s, fh, indent=1)
