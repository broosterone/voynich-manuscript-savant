import unicodedata, collections

def clean_line(text):
    normalized = unicodedata.normalize("NFD", text)
    no_diacritics = "".join(c for c in normalized if unicodedata.category(c) != "Mn")
    replacements = {"\u00e6": "ae", "\u00c6": "ae", "\u0153": "oe", "\u0152": "oe",
                    "\u00f0": "d", "\u00d0": "d", "\u00fe": "th", "\u00de": "th",
                    "\u0142": "l", "\u0141": "l", "\u00df": "ss", "\u00f8": "o", "\u00d8": "o"}
    replaced = "".join(replacements.get(c, c) for c in no_diacritics)
    cleaned = "".join(c for c in replaced if c.isalpha()).upper()
    cleaned = cleaned.replace("W", "UU").replace("J", "I").replace("K", "C")
    return cleaned.lower()

text = clean_line(open('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave23/c2b-hmm/data/latin_lm.txt').read())
print('LM letters', len(text), 'alphabet', ''.join(sorted(set(text))))
cnt = collections.Counter(text)
total = sum(cnt.values())
print('unigram', {c: round(n/total,4) for c,n in cnt.most_common()})
bg = collections.Counter(zip(text, text[1:]))
print('top bigrams', bg.most_common(15))
# conditional for q
q = {b: n for (a,b), n in bg.items() if a=='q'}
tot = sum(q.values())
print('P(.|q)', sorted([(b, round(n/tot,3)) for b,n in q.items()], key=lambda x:-x[1])[:5])
u = {a: n for (a,b), n in bg.items() if b=='u'}
tot = sum(u.values())
print('P(u|.)', sorted([(a, round(n/tot,3)) for a,n in u.items()], key=lambda x:-x[1])[:8])
