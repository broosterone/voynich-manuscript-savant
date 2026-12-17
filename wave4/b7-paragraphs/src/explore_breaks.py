import sys, collections, re, random
sys.path.insert(0, 'src')
import ivtff
SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
doc = ivtff.parse_file(f'{SHARED}/ZL3b-n.txt', 'ZL')
lines = []
for page in doc['page_order']:
    for lineno, rec in sorted(doc['pages'][page]['lines'].items()):
        if rec['meta'].startswith('P') or rec['meta'][1:2] == 'P':
            toks = [t for t in rec['tokens'] if re.fullmatch(r'[a-z]+', t)]
            if toks: lines.append(toks)
vocab = collections.Counter(t for ln in lines for t in ln)
print('lines', len(lines), 'vocab', len(vocab))
# candidate concatenations at line breaks
cand = [(lines[i][-1], lines[i+1][0], lines[i][-1]+lines[i+1][0]) for i in range(len(lines)-1)]
real = sum(1 for a,b,c in cand if c in vocab)
# null: pair random last and first tokens
random.seed(1)
lasts = [a for a,b,c in cand]; firsts = [b for a,b,c in cand]
null = []
for _ in range(1000):
    k = 0
    for a in lasts:
        b = random.choice(firsts)
        if a+b in vocab: k += 1
    null.append(k)
print('real concat in vocab:', real, '/', len(cand), ' null mean:', sum(null)/len(null), 'null max:', max(null))
# length profile of fragments
print('last-token length distribution (1-2):', collections.Counter(len(a) for a,b,c in cand if len(a)<=2).most_common(5))
print('first-token length distribution (1-2):', collections.Counter(len(b) for a,b,c in cand if len(b)<=2).most_common(5))
print('examples:', cand[:12])
# how often does the concatenation itself look like a frequent word
freqs = sorted(((vocab[c], a, b) for a,b,c in cand if c in vocab), reverse=True)[:15]
print('most frequent merged forms:', freqs)
