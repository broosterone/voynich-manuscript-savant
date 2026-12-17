import re, collections
BASE='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/'
LOC=re.compile(r'^<([^>]+)>\s*(.*)$')
def pagemap(fn):
    pm=collections.defaultdict(dict)
    for ln in open(BASE+fn, encoding='utf-8'):
        ln=ln.rstrip('\n')
        m=LOC.match(ln)
        if not m: continue
        loc=m.group(1)
        if loc.startswith('!') or '.' not in loc: continue
        p,n=loc.split(',')[0].split('.',1)
        pm[p][int(n)]=m.group(2)
    return pm
Z=pagemap('ZL3b-n.txt'); I=pagemap('IT2a-n.txt')
for p in ['f102r2','f102v1','f11v','f2r','f67v2','f89v2','f106r','f17r']:
    print('='*20, p)
    nums=sorted(set(Z[p])|set(I[p]))
    for n in nums:
        z=Z[p].get(n,'<MISSING>'); i=I[p].get(n,'<MISSING>')
        print(f'{n:>3} ZL: {z[:100]}')
        print(f'    IT: {i[:100]}')
