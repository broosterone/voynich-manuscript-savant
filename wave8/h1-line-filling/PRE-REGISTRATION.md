# H1 line-filling - PRE-REGISTRATION

Workstream H1 (line-filling mechanistic generator test), wave 8, Voynich assault,
2026-12-16. Written before any target statistic (line-final register, within-line
MI, position NMI, h2) of this workstream was computed. No word is assigned a meaning.

## Question

Can the line-level regularities of the Voynich text be reproduced by pure packing
mechanics - a scribe who fills each line to a target width by drawing words from the
lexicon until the line is full - without any linguistic or cryptographic dependence
between words? The regularities to explain:

1. **line-final register**: suffix class depends on position in line, strongest at
the last word (B6: ZL Cramer V = 0.1127 over 10 suffix classes x 5 positions;
last-vs-middle V = 0.228; IT V = 0.1214);
2. **within-line MI**: last glyph of word i vs first glyph of word i+1,
S_dep = 0.180 bits in ZL against 0.032 in Latin (E1), confirmed position-independent
in G1/G3;
3. **position NMI**: I(suffix; position)/H(suffix) = 0.0117 (ZL, B6);
4. **h2** = H(g_{i+1} | g_i) over within-word glyph pairs (C4/G3).

## Data

Read-only: `tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL, EVA-) and `IT2a-n.txt`
(IT, EVA-T), parsed with the IVTFF parser of wave2/b6-line-grammar (copied to
`src/ivtff.py`). Only paragraph-type lines (marker @ + = * & followed by P) are
used. Tokens are lowercased; a token is *clean* if it matches `^[a-z]{1,20}$`.
Dirty tokens are dropped from word statistics but keep their slot for position
classes (B6/G1 convention). GC2a is excluded (not EVA-comparable, as in B6/B8/E1).

Design inputs (descriptive, computed before this pre-registration):

| corpus | P lines | tokens | dirty | paragraph-end lines | width chars mean (min/med/max) | words/line mean | word length mean |
|---|---|---|---|---|---|---|---|
| ZL | 4,130 | 35,075 | 295 | 740 | 50.0 (3/52/143) | 8.49 | 5.00 |
| IT | 4,118 | 34,491 | 80 | 772 | 49.8 (3/52/145) | 8.38 | 5.07 |

Width of a line = sum of token string lengths + one unit per inter-token space.

## Generators

Lexicon = clean token occurrences of the same corpus, drawn by unigram frequency
(full type inventory, hapax included). Width unit = EVA characters, one space = 1.
Each observed P line gives one generated line with the same target width W (the
observed width of that line). R = 200 replicates per generator and corpus,
seeds 20261216 + r.

- **LF-CUT (primary)**: start the line empty; draw w from the unigram lexicon;
  place it if width + (1 if nonempty) + len(w) <= W; otherwise stop the line
  (the rejected word is discarded). If an empty line cannot fit any drawn word
  after 100 draws, it is filled with the shortest lexicon type. This is a scribe
  who stops before overflow.
- **LF-OVER**: place words until width >= W (the crossing word is placed; lines may
  overflow). A scribe who squeezes the last word.
- **LF-LEN**: same filling rule as LF-CUT, but the sampler is length-first:
  draw L from the empirical clean-token length distribution, then a type of length
  L uniformly (frequency ignored). Isolates the length distribution from the
  word-frequency profile.
- **UNI (control)**: no packing: each line gets the observed number of slots, each
  clean slot an i.i.d. unigram word, dirty slots stay empty (None). Isolates packing
  from mere unigram sampling.

Pre-registered robustness runs: LF-CUT on IT; LF-CUT with glyph-count width
(greedy EVA glyph split) on ZL; LF-CUT with target widths drawn i.i.d. from the
empirical width distribution; register statistics restricted to non-paragraph-end
lines.

## Statistics (same definitions as B6/G1/G3)

- Glyphs: greedy longest match over `cth ckh cph cfh ch sh` else one character.
- **S_dep** = I(last glyph of w_i ; first glyph of w_{i+1}) over adjacent clean
  within-line pairs, minus the mean over within-line permutations of the second
  sequence (B = 99 permutations per generated replicate, 999 for observed texts).
- **h2** = H(g_{i+1} | g_i) over all within-word adjacent glyph pairs.
- **Register**: suffix classes -edy -dy -aiin -ey -ol -ar -al -or -in other
  (longest match first, B6 scheme) x position first/second/middle/penultimate/last,
  on lines with n >= 5 slots. Cramer V, NMI = I(suffix; position)/H(suffix),
  last-vs-middle V, per-suffix odds ratio last vs middle (Haldane +0.5).
- **Position NMI** (3 classes): first/middle/last over all lines n >= 2, NMI.

## Decision rule

For each statistic, diff = mean over replicates - observed value. Margins:
S_dep 0.01 bits (E1/G3 equivalence margin), register V 0.02, position NMI 0.003,
h2 0.05 bits. Verdicts: REPRODUCED if |diff| <= margin; UNDER-EXPLAINED if
diff < -margin; OVERSHOOT if diff > +margin. Intervals are the 2.5-97.5
percentiles over replicates and are always reported. Primary decision: ZL, LF-CUT.
Register pattern: Spearman rho over the 10 suffix classes between log odds ratios
(generated mean vs observed); PATTERN-REPRODUCED if rho >= 0.7, PARTIAL 0.4-0.7,
NOT < 0.4.

## Pre-registered predictions

- P1 register: LF-CUT gives V above the shuffle floor (~0.02) but below observed;
  pattern PARTIAL at best, because packing biases only the length of the last word
  while the observed register also depletes short suffixes (-ey, -ol, -or) at line
  end. LF-OVER biases the last word long (opposite direction). UNI is at the floor.
- P2 within-line MI: every LF variant is UNDER-EXPLAINED. Packing couples adjacent
  words only through length, so S_dep should stay below 0.05 bits against 0.18
  observed. UNI is at the noise floor.
- P3 position NMI: LF-CUT reproduces part of it (last-word length bias); verdict
  open between REPRODUCED and UNDER.
- P4 h2: REPRODUCED for every variant; within-word glyph statistics are carried by
  the lexicon and packing cannot change them materially.

## Controls and validation

- UNI is the negative control for packing: flat register, ~0 MI.
- Positive control for the MI estimator: SYN-COPY = ZL unigram stream where with
  probability 0.2 the previous word is copied; S_dep must rise well above 0.05 bits.
- Implementation checks: the width rule holds on every generated line (except the
  empty-line edge rule), the generated unigram matches the input (total variation),
  mean words per line close to observed.

## Multiple comparisons

Four statistics x two corpora x four generators. Only the primary decision
(ZL/LF-CUT) is confirmatory; all others are descriptive and reported with intervals,
never as claims without that label.
