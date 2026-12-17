#!/usr/bin/env python3
"""Extract the f116v block from the shared ZL3b-n.txt, verbatim.

The shared ZL transcription has exactly one text line for f116v
(<f116v.1,@Lx>) plus three comment lines that describe the extraneous
(Latin-script) writing of lines 0-2. Together these are the four written
lines of f116v (numbered 0-3 by Stolfi).

Outputs (in --outdir):
  zl-f116v-block.txt  the exact block, with source line numbers
  zl-four-lines.txt   the four written lines L0-L3, unmodified
  zl-tokens.csv       token-level script marking
  zl-summary.json     token and glyph-slot counts by script
"""
import argparse
import csv
import json
import os
import re

PROSE = {
    'page 235',
    'has "key-like" sequence',
    'has extraneous writing mixed with voynich script',
    'eva in < >, approximately:',
    'end of file',
}

# A glyph slot is a letter/digit or an illegible placeholder '*'.
# Separators '+', word spaces and the uncertainty delimiters <> are not slots.
SLOT_RE = re.compile(r"[A-Za-z0-9*]")


def parse_block(lines, first_lineno):
    block = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip('\n')
        block.append((first_lineno + i, line))
        i += 1
    return block


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('zl')
    ap.add_argument('--outdir', default='data')
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    with open(args.zl, encoding='utf-8') as fh:
        lines = fh.readlines()

    start = next(i for i, l in enumerate(lines) if l.startswith('<f116v>'))
    block = []
    for i in range(start, len(lines)):
        block.append((i + 1, lines[i].rstrip('\n')))

    with open(os.path.join(args.outdir, 'zl-f116v-block.txt'), 'w', encoding='utf-8') as fh:
        fh.write('# exact <f116v> block of ZL3b-n.txt (line numbers 1-based)\n')
        for n, l in block:
            fh.write(f'{n}: {l}\n')

    extraneous = []
    text_line = None
    for n, l in block:
        if l.startswith('# '):
            body = l[2:].strip()
            if body and body not in PROSE:
                extraneous.append((n, l))
        elif l.startswith('<f116v.'):
            text_line = (n, l)

    assert len(extraneous) == 3, extraneous
    assert text_line is not None

    # L3: Voynich words before <! ... >, Latin-script comment inside it.
    raw = text_line[1]
    m = re.match(r'^(<f116v\.\d+,[^>]*>)\s*(.*)$', raw)
    tag, content = m.group(1), m.group(2)
    lm = re.match(r'^(.*?)<!(.*)>$', content)
    voy_part, lat_part = lm.group(1), lm.group(2)

    four = [
        ('L0', 'comment line %d' % extraneous[0][0], extraneous[0][1]),
        ('L1', 'comment line %d' % extraneous[1][0], extraneous[1][1]),
        ('L2', 'comment line %d' % extraneous[2][0], extraneous[2][1]),
        ('L3', 'text line %d' % text_line[0], text_line[1]),
    ]
    with open(os.path.join(args.outdir, 'zl-four-lines.txt'), 'w', encoding='utf-8') as fh:
        fh.write('# The four written lines of f116v exactly as they appear in ZL3b-n.txt.\n')
        fh.write('# L0-L2 are comment lines; L3 is the complete <f116v.1,@Lx> text line.\n')
        for name, kind, text in four:
            fh.write(f'{name} [{kind}]: {text}\n')

    rows = []
    for name, kind, text in four:
        if name == 'L3':
            voy, lat = voy_part, lat_part
            for k, tok in enumerate(voy.split('.'), 1):
                if tok:
                    rows.append(dict(line=name, index=k, token=tok, script='V',
                                     uncertain='no', illegible='no', note='EVA Voynich words'))
            n_voy = sum(1 for tok in voy.split('.') if tok)
            for k, tok in enumerate(lat.split(), n_voy + 1):
                rows.append(dict(line=name, index=k, token=tok, script='L',
                                 uncertain='no', illegible='no', note='extraneous (Latin-script) writing'))
        else:
            body = text[2:] if text.startswith('# ') else text
            for tok in body.split():
                script = 'sep' if tok == '+' else 'L'
                uncertain = 'yes' if '<' in tok or '>' in tok else 'no'
                illegible = 'yes' if '*' in tok else 'no'
                rows.append(dict(line=name, index=len(rows) + 1, token=tok, script=script,
                                 uncertain=uncertain, illegible=illegible, note='extraneous (Latin-script) writing'))

    with open(os.path.join(args.outdir, 'zl-tokens.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['line', 'index', 'token', 'script', 'uncertain', 'illegible', 'note'])
        w.writeheader()
        w.writerows(rows)

    # Glyph slots, excluding markup (+ separators and <> delimiters).
    def slots(s):
        return len(SLOT_RE.findall(s))

    voy_slots = sum(slots(t['token']) for t in rows if t['script'] == 'V')
    lat_slots = sum(slots(t['token']) for t in rows if t['script'] == 'L')
    summary = dict(
        lines=4,
        tokens_total=len(rows),
        tokens_voynich_script=sum(1 for t in rows if t['script'] == 'V'),
        tokens_latin_script=sum(1 for t in rows if t['script'] == 'L'),
        tokens_separators=sum(1 for t in rows if t['script'] == 'sep'),
        glyph_slots_voynich=voy_slots,
        glyph_slots_latin=lat_slots,
        tokens_with_uncertain_markup=sum(1 for t in rows if t['uncertain'] == 'yes'),
        tokens_with_illegible_markup=sum(1 for t in rows if t['illegible'] == 'yes'),
    )
    with open(os.path.join(args.outdir, 'zl-summary.json'), 'w', encoding='utf-8') as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
