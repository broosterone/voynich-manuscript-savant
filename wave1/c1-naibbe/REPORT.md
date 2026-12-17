# C1 Naibbe: obtaining the specification and a verified implementation

Subagent workstream C1 (naibbe), 2026-12-16.
Project: Voynich assault, wave 1.

## Question

Can Michael Greshko's **Naibbe** verbose homophonic cipher specification
(Cryptologia 2025) be obtained from public sources, and can it be implemented
faithfully enough to (a) encrypt a few thousand words of Latin into
Voynich-like EVA ciphertext, (b) decrypt that ciphertext back to the exact
plaintext, and (c) match the author's published reference behaviour?

## Pre-registered criteria

Fixed before the control runs:

- **P1 (round trip):** 100% of non-empty lines decrypt exactly, and 0 tokens
  decode to an ambiguity/failure marker, in the encoder's unambiguous mode.
- **P2 (decoder equivalence):** my decoder agrees token-for-token with
  Greshko's published `decrypt_naibbe.py` on (a) his published Gallic example and
  (b) my generated ciphertext.
- **P3 (gross statistics):** EVA character unigram entropy H1 of my ciphertext
  is within 0.05 bit/char of Greshko's published Pliny ciphertext.

## Data

- **Primary specification** (author's repository, pinned commit
  `5145f526b52741a6dca14201147f687e62c7162e` of
  https://github.com/greshko/naibbe-cipher):
  `README.md`, `naibbe_v2.ipynb` (encoder), `decrypt_naibbe.py` (reference
  decoder), `references/naibbe_tables.csv` (glyph tables),
  `encrypted/examples/gallic_naibbe.txt` + `decrypted/examples/gallic_decrypted.txt`,
  `encrypted/nathist_output_ciphertext.txt` + `input/examples/nathist_book16.txt`.
  Code and data are MIT-licensed, Copyright (c) 2025 Michael A. Greshko.
- **Discovery/provenance:** `alxbouchard/voynich-research` (GitHub). Its
  `voynich_phase47/sources/naibbe/PROVENANCE.json` records the upstream
  commit and file hashes; its mirror files
  (`controls/references/naibbe_tables.csv`, `controls/decrypt_naibbe.py`) were
  used only to locate the primary sources, not trusted as the spec.
- **Latin plaintext:** Project Gutenberg eBook #218, *C. Iuli Caesaris De Bello
  Gallico, I-IV* (Latin). First 3,000 words from `GALLIA est omnis...`, saved as
  `data/naibbe_latin.txt`: 3,000 words, 21,116 characters with spaces,
  17,613 letters after normalization, 305 non-empty lines.
- **Voynich reference (read-only shared data):** `ZL3b-n.txt`, used only
  for descriptive statistics, never for fitting.

## Method

**Specification.** The full algorithm was recovered from the author's encoder
notebook and reference decoder; no approximation was needed for the core
cipher. In summary:

1. Normalize plaintext: NFD, strip diacritics, expand ae/oe etc., keep letters,
   fold J->I, K->C, W->UU, lowercase.
2. Delete spaces and randomly re-chunk the letter stream into 1- or 2-letter
   tokens, P(1-letter) = RESPACING/36 = 17/36.
3. Encode a 1-letter token as one *unigram* glyph; a 2-letter token as a
   *prefix* glyph for letter 1 plus a *suffix* glyph for letter 2.
4. Choose the glyph table (alpha, beta1, beta2, beta3, gamma1, gamma2) from a
   weighted shuffled card deck: 78-card weights 28/14/11/11/7/7 (52-card
   variant 20/8/8/8/4/4). This produces homophony.
5. In unambiguous mode, reject a bigram whose concatenated glyphs equal a
   unigram glyph or admit another bigram reading (max 10,000 retries).

`src/naibbe.py` reimplements the encoder and the decoder (basic mode,
mirroring `decrypt_naibbe.py`), plus a round-trip harness and CLI. Main run
parameters: seed 20261216, 78-card deck, RESPACING = 17, unambiguous = True.
The optional 3% output-space deletion is implemented (`respace_line`) but was
not applied to the main ciphertext file.

**Controls.** (i) My decoder vs the unmodified published `decrypt_naibbe.py`
(run through a minimal read-only pandas shim, `src/shim/pandas.py`) on the
Gallic example and on my ciphertext, compared with `diff`. (ii) The
reference decoder's Gallic output vs the author's published
`gallic_decrypted.txt`. (iii) Descriptive EVA statistics
(`src/compute_stats.py`): unigram entropy H1, within-token conditional
entropy H2 = H(next | prev), mean token length.

## Results

### P1: round trip (pass)

| quantity | value |
|---|---|
| non-empty lines | 305 |
| lines recovered exactly | 305 / 305 |
| ciphertext tokens | 11,554 (5,495 unigrams, 6,059 bigrams) |
| EVA characters | 61,022 |
| ambiguous or failed tokens | 0 |
| ambiguity retries | 449 |
| retry-limit hits | 0 |

### P2: decoder equivalence (pass)

- Gallic example: my output and the reference decoder's output are byte-identical (`diff` empty).
- My ciphertext: my output and the reference decoder's output are byte-identical.
- Reference decoder's Gallic output equals the author's published `gallic_decrypted.txt`.

### P3: gross statistics (pass)

| text | tokens | EVA chars | H1 | H2 (cond.) | mean length |
|---|---|---|---|---|---|
| VM ZL3b (all text) | 31,860 | 168,246 | 3.8594 | 2.0849 | 5.28 |
| Naibbe: Caesar (this work) | 11,554 | 61,022 | 3.8702 | 2.0222 | 5.28 |
| Naibbe: Pliny (Greshko) | 34,764 | 181,966 | 3.8678 | 2.0012 | 5.23 |

|H1(mine) - H1(Greshko)| = 0.0024 bit < 0.05, so P3 passes. Against the VM,
|H1 difference| = 0.0108 bit. This is a gross-statistics sanity check, not
evidence of decipherment.

### Secondary control: full published Pliny ciphertext (mixed/negative)

Decrypting Greshko's published `nathist_output_ciphertext.txt` (34,764
tokens, 1,640 lines) against `nathist_book16.txt` recovers 1,419/1,640 lines
exactly (86.5%). There are 247 ambiguous tokens; all line discrepancies are
shortfalls (-2 letters: 196 lines, -4: 24, -6: 1), consistent with the
published file having been produced by the non-unambiguous encoder variant
(or the CV/VC-reuse variant), where the basic decoder must choose among
multiple readings. This is a property of that ciphertext, not a disagreement
between my decoder and the reference decoder (P2 is exact on the same file).

## Limitations

- Exact per-token reproduction of a published ciphertext is impossible without
  the author's original RNG seed; agreement is statistical and behavioural.
- Only the core cipher is implemented. The author's wider repository also
  contains optional short-range/long-range CV-VC reuse mechanisms
  (`naibbe_cv_vc_reuse.py` in the mirror) which are not part of
  `src/naibbe.py`; the Pliny mismatch above is consistent with those variants.
- The glyph tables are the published CSV; the Zenodo supplementary archive
  (doi:10.5281/zenodo.16415087, original Excel implementations) was not
  downloaded.
- The deck is reset at each line, as in the author's notebook; this affects
  homophone draws but not correctness.
- H1/H2/length matching shows compatibility of gross statistics only. It does
  not establish that the Voynich Manuscript is Naibbe ciphertext, nor any
  letter mapping for the real manuscript.

## Next test

Implement the CV/VC reuse extensions from `naibbe_cv_vc_reuse.py` and check
whether the full Pliny published ciphertext then decrypts to 100%; in
parallel, compare full EVA n-gram and word-length distributions (and the
author's PCA pipeline) between my Caesar ciphertext and VM sections rather
than only H1/H2.

## Reproduction

```bash
cd /home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave1/c1-naibbe
python3 src/naibbe.py encrypt --input data/naibbe_latin.txt --outdir data --seed 20261216
python3 src/naibbe.py decrypt --input data/naibbe_ciphertext.txt
python3 src/run_reference_decrypt.py data/gallic_naibbe.txt data/gallic_ref_decrypted.txt
python3 src/compute_stats.py /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt     data/naibbe_ciphertext.txt data/nathist_output_ciphertext.txt
```

## Files

- `REPORT.md` - this report.
- `src/naibbe.py` - encoder, decoder, round-trip harness, CLI.
- `src/compute_stats.py` - descriptive EVA statistics.
- `src/run_reference_decrypt.py`, `src/shim/pandas.py` - control harness for the
  published reference decoder (pandas is not installed in this environment).
- `data/naibbe_latin.txt` - 3,000-word Latin sample (Gutenberg #218).
- `data/naibbe_tables.csv` - Greshko's published glyph tables.
- `data/naibbe_ciphertext.txt`, `data/naibbe_plaintext_respaced.txt`,
  `data/naibbe_decrypted.txt`, `data/naibbe_report.json` - main run output.
- `data/stats.txt` - statistics table.
- `data/gallic_*.txt`, `data/nathist_*`, `data/decrypt_naibbe.py`, upstream
  `README.md` and notebooks - fetched reference material for the controls.
