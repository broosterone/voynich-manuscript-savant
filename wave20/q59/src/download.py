#!/usr/bin/env python3
"""Download the 119 herbal pages of the Codex colour sample at 900 px width from Yale IIIF."""
import json, os, re, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
meta = {}
for l in open(ZL, encoding='latin-1'):
    m = re.match(r'<(f\w+)>\s+<!(.*)>', l)
    if m: meta[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
coul = json.load(open(os.path.join(HERE, 'codex', 'COULEURS.json')))
idx = {e['label']: e for e in json.load(open(os.path.join(HERE, 'codex', 'image_index.json')))}
import importlib.util
spec = importlib.util.spec_from_file_location('commun', os.path.join(HERE, 'codex', 'commun.py'))
commun = importlib.util.module_from_spec(spec); spec.loader.exec_module(commun)
pages = {p['folio']: {w for l in p['lignes'] for w in l if w} for p in commun.lire_ivtff(ZL)}
fol = sorted(f for f in meta if meta[f].get('I') == 'H' and f in coul and f in pages)
outdir = os.path.join(ROOT, 'data', 'img900')
plan = []
for f in fol:
    e = idx[f[1:]]
    url = e['url'].replace('/full/full/', '/full/900,/')
    dst = os.path.join(outdir, f + '.jpg')
    plan.append(dict(folio=f, url=url, path=dst))
    if os.path.exists(dst) and os.path.getsize(dst) > 10000:
        continue
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                data = r.read()
            open(dst, 'wb').write(data)
            break
        except Exception as ex:
            print('retry', f, attempt, ex, flush=True); time.sleep(2 + 2 * attempt)
    else:
        print('FAILED', f, flush=True)
json.dump(plan, open(os.path.join(ROOT, 'data', 'download_plan.json'), 'w'), indent=1)
print('done', len(plan), sum(os.path.exists(p['path']) for p in plan), flush=True)
