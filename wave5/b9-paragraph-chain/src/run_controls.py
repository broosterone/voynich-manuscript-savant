"""B9 paragraph chaining: Latin and TIMM generator controls."""
import json
import re
import sys
import time
import unicodedata
import collections
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
B7 = Path('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave4/b7-paragraphs/data')
C4 = Path('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave3/c4-battery/data')

CLEAN = re.compile(r'[a-z]+')
STATS = ['M_letter', 'NMI_letter', 'M_first', 'NMI_first', 'OR_G', 'M_type', 'NMI_type', 'EQ', 'R2']
TWO_SIDED = ('OR_G',)


def latin_tokens(line):
    line = line.lower()
    line = line.replace('\u00e6', 'ae').replace('\u0153', 'oe')
    line = unicodedata.normalize('NFKD', line)
    line = ''.join(c for c in line if not unicodedata.combining(c))
    return CLEAN.findall(line)


def parse_gutenberg(path):
    raw = path.read_text(encoding='utf-8', errors='replace')
    m1 = re.search(r'\*\*\* START OF[^\n]*\n', raw)
    m2 = re.search(r'\*\*\* END OF', raw)
    body = raw[m1.end():m2.start()] if m1 and m2 else raw
    blocks, cur = [], []
    for line in body.splitlines():
        if line.strip():
            cur.append(line)
        else:
            if cur:
                blocks.append(cur)
                cur = []
    if cur:
        blocks.append(cur)
    paragraphs = []
    for block in blocks:
        lines = [latin_tokens(ln) for ln in block]
        lines = [ln for ln in lines if ln]
        words = [w for ln in lines for w in ln]
        if len(words) < 20:
            continue
        paragraphs.append({'lines': lines, 'words': words})
    return paragraphs


def code_paragraphs(paragraphs, vocab):
    for p in paragraphs:
        p['_vocab'] = vocab
        for w in p['words']:
            vocab(w)
    for p in paragraphs:
        p['_first_code'] = vocab(p['words'][0])
        p['_last_code'] = vocab(p['words'][-1])


def single_block_sets(paragraphs, block_sizes=None):
    """Pair sets over a paragraph sequence; block_sizes cuts it into pseudo-pages."""
    if block_sizes is None:
        blocks = [list(range(len(paragraphs)))]
    else:
        blocks, i, j = [], 0, 0
        while i < len(paragraphs):
            k = block_sizes[j % len(block_sizes)]
            blocks.append(list(range(i, min(i + k, len(paragraphs)))))
            i += k
            j += 1
    order_blocks, adj_blocks, wi_blocks, line_blocks, adjw_blocks = [], [], [], [], []
    for blk in blocks:
        paras = [paragraphs[i] for i in blk]
        if len(paras) >= 2:
            order_blocks.append({
                'uf': np.array([p['_first_code'] for p in paras], dtype=np.int64),
                'ul': np.array([p['_last_code'] for p in paras], dtype=np.int64),
                'vf': np.array([p['_first_code'] for p in paras], dtype=np.int64),
                'vl': np.array([p['_last_code'] for p in paras], dtype=np.int64),
            })
            adj_blocks.append({
                'u': np.array([a['_last_code'] for a, b in zip(paras, paras[1:])], dtype=np.int64),
                'v': np.array([b['_first_code'] for a, b in zip(paras, paras[1:])], dtype=np.int64),
            })
        wi_blocks.append({
            'u': np.array([p['_first_code'] for p in paras], dtype=np.int64),
            'v': np.array([p['_last_code'] for p in paras], dtype=np.int64),
        })
        us, vs = [], []
        for p in paras:
            for l1, l2 in zip(p['lines'], p['lines'][1:]):
                if l1 and l2:
                    us.append(p['_vocab'](l1[-1]))
                    vs.append(p['_vocab'](l2[0]))
        if us:
            line_blocks.append({'u': np.array(us, dtype=np.int64), 'v': np.array(vs, dtype=np.int64)})
        us, vs = [], []
        for p in paras:
            w = p['words']
            for a, b in zip(w, w[1:]):
                us.append(p['_vocab'](a))
                vs.append(p['_vocab'](b))
        if us:
            adjw_blocks.append({'u': np.array(us, dtype=np.int64), 'v': np.array(vs, dtype=np.int64)})
    return {
        'CHAIN': C.PairSet('CHAIN', 'order', order_blocks, ukey='ul', vkey='vf'),
        'FF': C.PairSet('FF', 'order', order_blocks, ukey='uf', vkey='vf'),
        'LL': C.PairSet('LL', 'order', order_blocks, ukey='ul', vkey='vl'),
        'CHAIN_ADJ': C.PairSet('CHAIN_ADJ', 'exchange', adj_blocks),
        'WI': C.PairSet('WI', 'exchange', wi_blocks),
        'LINE': C.PairSet('LINE', 'exchange', line_blocks),
        'ADJ': C.PairSet('ADJ', 'exchange', adjw_blocks),
    }


def zl_page_sizes():
    pages = C.load_voynich_pages(B7 / 'paragraphs_zl.jsonl')
    return [len(v) for v in pages.values()]


def run_corpus(name, paragraphs, vocab, block_sizes=None, B=1000):
    code_paragraphs(paragraphs, vocab)
    lut = C.LetterLUT({v: k for k, v in vocab.code.items()})
    sets = single_block_sets(paragraphs, block_sizes)
    res = {}
    for ps_name in ['CHAIN', 'CHAIN_ADJ', 'FF', 'LL', 'WI', 'LINE', 'ADJ']:
        stats = STATS + (['dLL'] if ps_name == 'CHAIN' else [])
        t = time.time()
        res[ps_name] = C.run_pair_set(sets[ps_name], lut, stats, B=B, two_sided=TWO_SIDED)
        res[ps_name]['_N'] = int(len(sets[ps_name].observed().u))
        print(f'  {name} {ps_name}: N={res[ps_name]["_N"]} ({time.time()-t:.1f}s)', flush=True)
    return res


def save(out):
    with open(DATA / 'controls_results.json', 'w') as f:
        json.dump(out, f, indent=1)


def main():
    t0 = time.time()
    out = {}
    vocab = C.Vocab()
    caesar1 = parse_gutenberg(B7 / 'caesar_gallic_wars_latin.txt')
    caesar2 = parse_gutenberg(B7 / 'caesar_gallic_wars_V-VIII_latin.txt')
    caesar = caesar1 + caesar2
    augustine = parse_gutenberg(B7 / 'augustine_confessiones_latin.txt')
    sizes = zl_page_sizes()
    print('Caesar paragraphs', len(caesar), 'Augustine', len(augustine), flush=True)
    out['Caesar_pooled'] = run_corpus('Caesar', caesar, vocab, block_sizes=[len(caesar1), len(caesar2)])
    save(out)
    out['Caesar_pseudo_pages'] = run_corpus('CaesarPP', caesar, vocab, block_sizes=sizes)
    save(out)
    out['Augustine'] = run_corpus('Augustine', augustine, vocab)
    save(out)

    # TIMM generator on the ZL page/paragraph/line skeleton
    zl_pages = C.load_voynich_pages(B7 / 'paragraphs_zl.jsonl')
    corpora = json.load(open(C4 / 'corpora_full.json'))
    timm = [w for line in corpora['TIMM'] for w in line]
    timm = [w for w in timm if re.fullmatch(r'[a-z]+', w)]
    print('TIMM clean tokens', len(timm), flush=True)
    stream = timm * 2  # cycle if needed
    pos = 0
    timm_paras = []
    for page, paras in zl_pages.items():
        for p in paras:
            lines = []
            for ln in p['lines']:
                take = stream[pos:pos + len(ln)]
                pos += len(ln)
                lines.append(take)
            timm_paras.append({'lines': lines, 'words': [w for ln in lines for w in ln],
                               'page': page})
    out['TIMM_voynich_skeleton'] = run_corpus('TIMM', timm_paras, vocab, block_sizes=sizes)
    save(out)
    print(f'controls done {time.time()-t0:.0f}s', flush=True)
    print('saved controls_results.json')


if __name__ == '__main__':
    main()
