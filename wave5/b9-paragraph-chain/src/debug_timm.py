
import json, re, sys
sys.path.insert(0, 'src')
import common as C
import run_controls as RC
from pathlib import Path
B7 = Path('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave4/b7-paragraphs/data')
C4 = Path('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave3/c4-battery/data')
zl_pages = C.load_voynich_pages(B7 / 'paragraphs_zl.jsonl')
corpora = json.load(open(C4 / 'corpora_full.json'))
timm = [w for line in corpora['TIMM'] for w in line]
timm = [w for w in timm if re.fullmatch(r'[a-z]+', w)]
print('tokens', len(timm), 'sample', timm[:10])
stream = timm * 2
pos = 0
timm_paras = []
for page, paras in zl_pages.items():
    for p in paras:
        lines = []
        for ln in p['lines']:
            take = stream[pos:pos + len(ln)]
            pos += len(ln)
            lines.append(take)
        timm_paras.append({'lines': lines, 'words': [w for ln in lines for w in ln], 'page': page})
print('paras', len(timm_paras), 'min words', min(len(p['words']) for p in timm_paras))
vocab = C.Vocab()
RC.code_paragraphs(timm_paras, vocab)
lut = C.LetterLUT({v: k for k, v in vocab.code.items()})
sizes = [len(v) for v in zl_pages.values()]
sets = RC.single_block_sets(timm_paras, sizes)
print({k: len(v.observed().u) for k, v in sets.items()})
r = C.run_pair_set(sets['CHAIN'], lut, ['M_letter', 'NMI_letter'], B=50)
print(r)
