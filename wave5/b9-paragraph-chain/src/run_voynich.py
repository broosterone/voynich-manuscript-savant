"""B9 paragraph chaining: Voynich analysis (ZL primary, IT replication)."""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
B7 = Path('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave4/b7-paragraphs/data')

STATS = ['M_letter', 'NMI_letter', 'M_first', 'NMI_first', 'OR_G', 'M_type', 'NMI_type', 'EQ', 'R2']
TWO_SIDED = ('OR_G',)


def prepare(pages, vocab):
    for page, paras in pages.items():
        for p in paras:
            for w in p['words']:
                vocab(w)
    for page, paras in pages.items():
        for p in paras:
            p['_vocab'] = vocab
            p['_first_code'] = vocab(p['words'][0])
            p['_last_code'] = vocab(p['words'][-1])


def section_shuffle_blocks(pages):
    """Null S: shuffle paragraphs within each section, deal into the page slots."""
    blocks = []
    by_section = {}
    for page, paras in pages.items():
        by_section.setdefault(paras[0]['section'], []).append((page, paras))
    for sec, entries in by_section.items():
        paras = [p for _, ps in entries for p in ps]
        order = np.random.Generator(np.random.PCG64(C.SEED + 101)).permutation(len(paras))
        shuffled = [paras[i] for i in order]
        it = iter(shuffled)
        for page, ps in entries:
            assigned = [next(it) for _ in ps]
            blocks.append({
                'page': page, 'section': sec, 'lang': assigned[0]['lang'],
                'uf': np.array([p['_first_code'] for p in assigned], dtype=np.int64),
                'ul': np.array([p['_last_code'] for p in assigned], dtype=np.int64),
                'vf': np.array([p['_first_code'] for p in assigned], dtype=np.int64),
                'vl': np.array([p['_last_code'] for p in assigned], dtype=np.int64),
            })
    return blocks


def run_section_null(pages, lut, B=1000):
    """M_letter of CHAIN under Null S (section-level paragraph shuffle)."""
    blocks = section_shuffle_blocks(pages)
    ps = C.PairSet('CHAIN', 'order', blocks, ukey='ul', vkey='vf')
    obs = C.stat_values(ps.observed(), lut, ['M_letter'])['M_letter']
    rng = np.random.Generator(np.random.PCG64(C.SEED + 202))
    null = []
    for _ in range(B):
        null.append(C.stat_values(ps.null(rng), lut, ['M_letter'])['M_letter'])
    return C.summarize({'M_letter': obs}, {'M_letter': null})['M_letter']


def main():
    t0 = time.time()
    out = {}
    for tp, fname in [('ZL', 'paragraphs_zl.jsonl'), ('IT', 'paragraphs_it.jsonl')]:
        print(f'== {tp} ==', flush=True)
        pages = C.load_voynich_pages(B7 / fname)
        vocab = C.Vocab()
        prepare(pages, vocab)
        lut = C.LetterLUT({v: k for k, v in vocab.code.items()})
        sets = C.make_voynich_pair_sets(pages)
        res = {}
        for name in ['CHAIN', 'CHAIN_ADJ', 'FF', 'LL', 'WI', 'LINE', 'ADJ']:
            stats = STATS + (['dLL'] if name in ('CHAIN', 'WI') else [])
            t = time.time()
            res[name] = C.run_pair_set(sets[name], lut, stats, B=1000, two_sided=TWO_SIDED)
            res[name]['_N'] = int(len(sets[name].observed().u))
            print(f'  {name}: N={res[name]["_N"]} ({time.time()-t:.1f}s)', flush=True)
        res['CHAIN_nullS'] = run_section_null(pages, lut)
        print(f'  CHAIN_nullS done ({time.time()-t0:.0f}s)', flush=True)

        # descriptive breakdowns of CHAIN M_letter by section and Currier language
        chain_blocks = sets['CHAIN'].blocks
        for key, field in [('section', 'section'), ('lang', 'lang')]:
            groups = sorted({b[field] for b in chain_blocks})
            table = {}
            for g in groups:
                sub = [b for b in chain_blocks if b[field] == g]
                n = sum(len(b['ul']) - 1 for b in sub)
                if n < 20:
                    continue
                subps = C.PairSet('CHAIN', 'order', sub, ukey='ul', vkey='vf')
                r = C.run_pair_set(subps, lut, ['M_letter'], B=1000)
                r['N'] = int(n)
                table[g] = r['M_letter']
            res[f'CHAIN_by_{key}'] = table
        out[tp] = res
        print(f'  done {tp} at {time.time()-t0:.0f}s', flush=True)
    DATA.mkdir(exist_ok=True)
    with open(DATA / 'voynich_results.json', 'w') as f:
        json.dump(out, f, indent=1)
    print('saved', DATA / 'voynich_results.json')


if __name__ == '__main__':
    main()
