import re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file
DATA = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
CLEAN = re.compile(r'^[a-z]+$')
def is_prose(meta):
    return len(meta) >= 2 and meta[0] in '@+*=~&' and meta[1] == 'P'
def rows(fn):
    parsed = parse_file(str(DATA / fn), 'X'); out=[]
    for page in parsed['page_order']:
        hdr = parsed['pages'][page]['header']
        if hdr.get('L') not in ('A','B'): continue
        for ln in sorted(parsed['pages'][page]['lines']):
            rec = parsed['pages'][page]['lines'][ln]
            if not is_prose(rec['meta']): continue
            toks = rec['tokens']; fl = rec['flags']
            for j,(tok,f) in enumerate(zip(toks,fl),1):
                if f or not CLEAN.match(tok): continue
                rem = sum(len(t) for t in toks[j:] if CLEAN.match(t))
                out.append(dict(page=page,line=ln,field=j,nf=len(toks),word=tok,hand=hdr.get('H','?'),lang=hdr.get('L'),rem=rem))
    return out
for fn in ['IT2a-n.txt','ZL3b-n.txt']:
    R=rows(fn)
    print(fn)
    print(' hand x lang:', Counter((r['hand'],r['lang']) for r in R))
    tgt=[r for r in R if re.fullmatch(r'(o|qo)(k|t)(ee?)(d?y)',r['word'])]
    print(' targets:',len(tgt),'pages:',len({r['page'] for r in tgt}))
    rem=[r['rem'] for r in tgt]
    rem.sort()
    import statistics
    print(' remaining chars: min %d q25 %d median %d q75 %d max %d' % (rem[0],rem[len(rem)//4],rem[len(rem)//2],rem[3*len(rem)//4],rem[-1]))
    # triple e forms
    trip=Counter(w for r in R for w in [r['word']] if re.fullmatch(r'(o|qo)(k|t)eee(d?y)',w))
    print(' eee forms:', sum(trip.values()), dict(trip))
    # length distribution of k/t-family y/dy words
    fam=Counter()
    for r in R:
        m=re.fullmatch(r'(o|qo)(k|t)([a-z]+?)(d?y)', r['word'])
        if m: fam[len(r['word'])]+=1
    print(' k/t+y/dy family length dist:', dict(sorted(fam.items())))
