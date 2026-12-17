#!/usr/bin/env python3
"""Descriptive tables for B2 zodiac: per-page inventory, recurring tokens, month-word check."""
import csv, json
from collections import defaultdict, Counter

ORDER = ['f70v2','f70v1','f71r','f71v','f72r1','f72r2','f72r3','f72v3','f72v2','f72v1','f73r','f73v']
SIGN = {'f70v2':'Pisces','f70v1':'Aries','f71r':'Aries','f71v':'Taurus','f72r1':'Taurus',
        'f72r2':'Gemini','f72r3':'Cancer','f72v3':'Leo','f72v2':'Virgo','f72v1':'Libra',
        'f73r':'Scorpius','f73v':'Sagittarius'}
MONTH = {'Pisces':'March','Aries':'April','Taurus':'May','Gemini':'June','Cancer':'July',
         'Leo':'August','Virgo':'September','Libra':'October','Scorpius':'November','Sagittarius':'December'}
MONTH_DOC = {'f70v2':'Mars (March)','f70v1':'Abril (April)','f71v':'May'}

def load(path):
    rows = []
    with open(path, encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            if r['page'] in ORDER:
                rows.append(r)
    return rows

def per_page(path):
    rows = load(path)
    tab = {}
    for p in ORDER:
        toks = [r['token_norm'] for r in rows if r['page']==p]
        labs = [r['token_norm'] for r in rows if r['page']==p and r['tag'].lstrip('=+*@&').startswith('Lz')]
        loci = {r['locus'] for r in rows if r['page']==p}
        clocks = {r['clock_min'] for r in rows if r['page']==p and r['clock_min']}
        top = Counter(labs).most_common(5)
        tab[p] = {'sign':SIGN[p],'month':MONTH[SIGN[p]],'month_word_documented':MONTH_DOC.get(p,'-'),
                  'loci':len(loci),'tokens':len(toks),'label_tokens':len(labs),
                  'unique_tokens':len(set(toks)),'unique_labels':len(set(labs)),
                  'clock_positions':len(clocks),'top_labels':top}
    return tab

def recurring(path, labels_only=False):
    rows = load(path)
    sets = defaultdict(set)
    clocks = defaultdict(set)
    for r in rows:
        if labels_only and not r['tag'].lstrip('=+*@&').startswith('Lz'):
            continue
        sets[r['token_norm']].add(r['page'])
        if r['clock_min']:
            m = int(r['clock_min'])
            clocks[(r['token_norm'], r['page'])].add(f'{m//60:02d}:{m%60:02d}')
    out = []
    for t, ps in sets.items():
        if len(ps) >= 3:
            out.append({'token':t,'n_diagrams':len(ps),'diagrams':sorted(ps),
                        'clocks':{p:sorted(clocks.get((t,p),[])) for p in sorted(ps)}})
    out.sort(key=lambda x:(-x['n_diagrams'], x['token']))
    return out

def month_word_check(path):
    rows = load(path)
    toks = Counter(r['token_norm'] for r in rows)
    candidates = ['mar','mars','abril','april','may','maio','mayo','junio','julio','august','augusto',
                  'setembre','settembre','septembre','ottobre','octobre','novembre','decembre','genaro','febrero','janvier']
    return {c: toks.get(c,0) for c in candidates}

if __name__ == '__main__':
    res = {}
    for corpus, path in [('ZL','data/tokens_zl.csv'),('IT','data/tokens_it.csv')]:
        res[corpus] = {'per_page':per_page(path),
                       'recurring_labels_ge3':recurring(path, labels_only=True),
                       'recurring_all_ge3':recurring(path, labels_only=False),
                       'month_word_tokens':month_word_check(path)}
    with open('data/descriptives.json','w',encoding='utf-8') as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))
