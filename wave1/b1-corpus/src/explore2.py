import re, collections
BASE='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/'
LOC=re.compile(r'^<([^>]+)>\s*(.*)$')
def loci(fn):
    out=[]
    for ln in open(BASE+fn, encoding='utf-8'):
        ln=ln.rstrip('\n')
        m=LOC.match(ln)
        if not m: continue
        loc=m.group(1)
        if loc.startswith('!'): continue
        out.append((loc, m.group(2)))
    return out
for fn in ['ZL3b-n.txt','IT2a-n.txt','GC2a-n.txt']:
    L=loci(fn)
    pages=[]
    for loc,_ in L:
        p=loc.split('.')[0]
        if p not in pages: pages.append(p)
    print(fn, 'pages:', len(pages))
    print(' first:', pages[:6], '... last:', pages[-6:])
    # locus id shape survey
    shapes=collections.Counter(re.sub(r'[0-9]+','N',loc.split(',')[0].split('.',1)[1] if '.' in loc else '') for loc,_ in L)
    print(' line-id shapes:', shapes.most_common(8))
    meta=collections.Counter(loc.split(',',1)[1] for loc,_ in L if ',' in loc)
    print(' meta types:', meta.most_common(12))
print()
print('=== ZL special chars outside inline codes ===')
for loc,txt in loci('ZL3b-n.txt'):
    t=re.sub(r'<[^>]*>','',txt)
    for m in re.finditer(r'[@\[\]{};I!()#%&*+0-9]', t):
        s=max(0,m.start()-12); e=min(len(t),m.end()+12)
        print(loc, repr(t[s:e]))
