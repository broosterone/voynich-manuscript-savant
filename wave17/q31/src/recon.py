"""Sample-size reconnaissance (no hypothesis tests)."""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file

DATA = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
CLEAN = re.compile(r'^[a-z]+$')

def is_prose(meta):
    return len(meta) >= 2 and meta[0] in '@+*=~&' and meta[1] == 'P'

def words(fn):
    parsed = parse_file(str(DATA / fn), 'X')
    out = []
    for page in parsed['page_order']:
        hdr = parsed['pages'][page]['header']
        lang = hdr.get('L', '?')
        if lang not in ('A', 'B'):
            continue
        for ln in sorted(parsed['pages'][page]['lines']):
            rec = parsed['pages'][page]['lines'][ln]
            if not is_prose(rec['meta']):
                continue
            for j, (tok, fl) in enumerate(zip(rec['tokens'], rec['flags']), 1):
                if fl or not CLEAN.match(tok):
                    continue
                out.append((page, ln, j, len(rec['tokens']), tok, hdr))
    return out

for fn in ['IT2a-n.txt', 'ZL3b-n.txt']:
    W = words(fn)
    print(fn, len(W))
    fam = defaultdict(Counter)
    pat = re.compile(r'(o|qo)(k|t)(ee|e)([a-z]+)$')
    for page, ln, j, nf, tok, hdr in W:
        m = pat.fullmatch(tok)
        if m:
            fam[m.group(4)][m.group(3)] += 1
    for end, c in sorted(fam.items(), key=lambda t: -sum(t[1].values()))[:25]:
        print('  end=%-6s e=%-4d ee=%-4d' % (end, c['e'], c['ee']))
    n_ee = Counter(); n_e = Counter()
    for page, ln, j, nf, tok, hdr in W:
        for i, ch in enumerate(tok):
            if ch != 'e':
                continue
            nxt = tok[i+1] if i + 1 < len(tok) else 'END'
            if i + 1 < len(tok) and tok[i+1] == 'e':
                continue  # first of a double, counted from its second member
            if i > 0 and tok[i-1] == 'e':
                n_ee[nxt] += 1
            else:
                n_e[nxt] += 1
    chars = sorted(set(n_e) | set(n_ee))
    print('  next-char after single e vs after ee (top):')
    for ch in sorted(chars, key=lambda c: -(n_e[c] + n_ee[c]))[:14]:
        print('    %-4s e=%-5d ee=%-5d ee-rate=%.4f' % (ch, n_e[ch], n_ee[ch], n_ee[ch] / max(1, n_e[ch] + n_ee[ch])))
