import re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file
DATA = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
CLEAN = re.compile(r'^[a-z]+$')
def is_prose(meta):
    return len(meta) >= 2 and meta[0] in '@+*=~&' and meta[1] == 'P'
def words(fn):
    parsed = parse_file(str(DATA / fn), 'X'); out=[]
    for page in parsed['page_order']:
        hdr = parsed['pages'][page]['header']
        if hdr.get('L') not in ('A','B'): continue
        for ln in sorted(parsed['pages'][page]['lines']):
            rec = parsed['pages'][page]['lines'][ln]
            if not is_prose(rec['meta']): continue
            for j,(tok,f) in enumerate(zip(rec['tokens'],rec['flags']),1):
                if f or not CLEAN.match(tok): continue
                out.append(tok)
    return out
for fn in ['IT2a-n.txt','ZL3b-n.txt']:
    W=words(fn)
    print(fn)
    for pat,label in [(r'(o|qo)(k|t)(o|oo)(d?y)','o/oo'),(r'(o|qo)(k|t)(a|aa)(d?y)','a/aa'),
                      (r'(o|qo)(k|t)(e|ee|eee)(d?y)','e/ee/eee'),(r'(o|qo)(k|t)(i|ii)(d?y)','i/ii')]:
        c=Counter()
        for w in W:
            m=re.fullmatch(pat,w)
            if m: c[(m.group(3),m.group(4))]+=1
        print(' ',label, dict(c))
