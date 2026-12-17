#!/usr/bin/env python3
"""Condense every wave REPORT.md into a digest for the contribution ledger (F1b)."""
import os, re, glob, sys

BASE = "/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16"
OUT = os.path.join(BASE, "synthesis/f1b-ledger/work/digests")
os.makedirs(OUT, exist_ok=True)

def sections(text):
    """Split markdown by ## headings -> list (heading, body)."""
    parts = re.split(r'^(#{1,3}) ', text, flags=re.M)
    return parts

KEY = re.compile(r'(?i)(pre-?regist|réplic|replic|contr[oô]le|control|verdict|conclusion|headline|result)')

reports = [p for p in glob.glob(os.path.join(BASE, "wave*/**/REPORT.md"), recursive=True)
           if len(os.path.relpath(p, BASE).split(os.sep)) == 3]
reports.sort(key=lambda p: (int(re.search(r'wave(\d+)', p).group(1)), p))
for path in reports:
    rel = os.path.relpath(path, BASE)
    text = open(path, encoding='utf-8', errors='replace').read()
    lines = text.splitlines()
    title = next((l for l in lines if l.startswith('# ')), '# (no title)')
    m = re.search(r'wave(\d+)/([^/]+)/REPORT\.md', rel)
    wave, wid = m.group(1), m.group(2)
    has_prereg_file = os.path.exists(os.path.join(os.path.dirname(path), 'PRE-REGISTRATION.md'))
    digest = [f"=== {rel} ===", f"TITLE: {title[2:]}", f"PRE-REG-FILE: {has_prereg_file}"]
    # French abstract
    fr = re.search(r'##\s+Résumé[^\n]*\n(.*?)(?=\n## |\Z)', text, flags=re.S)
    if fr:
        body = re.sub(r'\s+', ' ', fr.group(1)).strip()
        digest.append("FR-ABSTRACT: " + body[:2600])
    else:
        # first Results-like section
        res = re.search(r'##[^\n]*(?:Results|Résultats|Resultats)[^\n]*\n(.*?)(?=\n## |\Z)', text, flags=re.S|re.I)
        if res:
            body = re.sub(r'\s+', ' ', res.group(1)).strip()
            digest.append("RESULTS-EXCERPT: " + body[:1800])
        else:
            digest.append("HEAD: " + re.sub(r'\s+', ' ', '\n'.join(lines[:30]))[:1200])
    # Key-term lines (short samples)
    seen = {}
    for l in lines:
        for k in ('pre-?regist', 'réplic', 'replic', 'contrôle|control'):
            if re.search(k, l, flags=re.I):
                keyname = 'prereg' if 'regist' in k else ('repl' if 'plic' in k else 'ctrl')
                lst = seen.setdefault(keyname, [])
                if len(lst) < 4 and len(l) < 300:
                    lst.append(l.strip())
    for k, v in seen.items():
        digest.append(f"{k.upper()}-LINES: " + " | ".join(v))
    out = os.path.join(OUT, f"wave{int(wave):02d}__{wid}.txt")
    open(out, 'w', encoding='utf-8').write("\n".join(digest) + "\n")
print(f"wrote {len(reports)} digests to {OUT}")
