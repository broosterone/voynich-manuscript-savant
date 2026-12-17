"""Corpus loading for Q57 (multi-spelling repertoire).

All source files are read-only inputs from elsewhere in the workspace.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ivtff

ROOT = '/home/one/.openclaw/workspace'
PROJ = ROOT + '/projects/voynich-assault-2026-12-16'
VOY = ROOT + '/tmp/voynich-2026-12-16'

CLEAN_RE = re.compile(r'^[a-z]{1,20}$')

def voynich_tokens(path, paragraph_only=True):
    """Return list of (page, line, token) for clean tokens."""
    doc = ivtff.parse_file(path, os.path.basename(path))
    out = []
    for page in doc['page_order']:
        for lineno, rec in sorted(doc['pages'][page]['lines'].items()):
            meta = rec['meta']
            if paragraph_only and 'P' not in meta:
                continue
            for tok in rec['tokens']:
                if CLEAN_RE.match(tok):
                    out.append((page, lineno, tok))
    return out

def plain_text_tokens(path, lowercase=True):
    txt = open(path, encoding='utf-8', errors='replace').read()
    toks = re.findall(r"[^\W\d_]+(?:['-][^\W\d_]+)*", txt)
    if lowercase:
        toks = [t.lower() for t in toks]
    return toks
