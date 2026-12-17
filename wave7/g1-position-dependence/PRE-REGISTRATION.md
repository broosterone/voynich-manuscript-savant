# G1 position-mediated - PRE-REGISTRATION

Workstream G1 (position-mediated dependence), wave 7, Voynich assault, 2026-12-16.
This document is written before any statistic of this workstream is computed.
Folder: `wave7/g1-position-dependence/`.

## Question

Is the within-line dependence between adjacent words / word-boundary glyphs
(measured as S_dep = 0.180 bits in ZL and 0.032 in Latin prose by E1, wave2/e1-bounds)
explained by position in line? If conditioning on position class drives the
dependence to near zero, it is position-mediated (line mechanics), not syntax.
The reverse direction is also measured: how much do position classes predict the
word class?

## Data (read-only copies in data/)

| corpus | source | lines |
|---|---|---|
| ZL | ZL3b-n.txt (EVA-), P-type lines only | 4,130 |
| IT | IT2a-n.txt (EVA-T), P-type lines only | 4,118 |
| LATIN | Caesar, Gutenberg #218 (prose) | 2,152 |
| NAIBBE | Naibbe homophonic ciphertext of the Latin (secondary control) | 2,152 |
| TIMM | Timm/Schinner-style self-citation text (secondary control) | 5,282 |

GC2a (v101) is excluded: its alphabet is not EVA-comparable (same exclusion as
B6, B8 and E1).

## Tokens

- ZL/IT: a token is clean iff it matches `^[a-z]{1,20}$` after lowercasing.
  Non-clean tokens are dropped but keep their position slot (B6 convention).
- LATIN/NAIBBE/TIMM: a token is clean iff it matches `^[a-z]{1,20}$` after
  lowercasing; lines are the corpus's own lines.
- Only clean tokens enter any statistic. Adjacent pairs are consecutive clean
  tokens (i, i+1) within a line.

## Position classes (fixed before results)

Exactly the B6 scheme on the full token list (0-based index i, line length n):
first (i = 0), second (i = 1), last (i = n-1), penultimate (i = n-2), else middle.
Priority in short lines: first, second, last, penultimate are checked in that
order, so in a 3-token line the middle token is "second", not "penultimate".

- Primary: lines with n >= 5 tokens (all five classes distinct).
- Robustness: all lines with n >= 2 (same scheme).

For an adjacent pair the conditioning class is C = (position of i, position of
i+1), at most 25 cells.

## Statistics (all in bits, plug-in estimates)

Notation: X = word i, Y = word i+1 in the pair stream; A = last glyph of word i,
B = first glyph of word i+1.

1. **Word level.** Vocabulary = words with corpus count >= 5, all others UNK
   (sensitivity: >= 2, >= 20, full vocabulary). `MI = I(X;Y)`;
   `CMI = I(X;Y | C)`.
2. **Glyph-boundary level (E1's S_dep).** `I_dep = I(A;B)` (glyph alphabets are
   small, no pooling); `CMI_dep = I(A;B | C)`. This reproduces E1's S_dep
   definition so the 0.18/0.032 claim is tested at its own level.
3. **Reverse.** Over all clean token slots in the primary line set:
   `I(Pos; S)` with S = word class = last two characters of the token
   (language-agnostic; for ZL also the B6 EVA suffix classes as a cross-check),
   and `I(Pos; W)` with the UNK vocabulary. Normalised NMI = I / H(S).

## Null models and bias correction (seeded, seed 20261216)

- **Shuffle null (B = 499).** Permute the clean tokens within each line.
  Bias-corrected total dependence: `Delta_MI = MI_obs - mean(MI_shuf)`
  (and `Delta_dep = I_dep_obs - mean(I_dep_shuf)`, E1's exact convention).
- **Position-only surrogate (B = 199).** For each slot with position class p,
  draw a word i.i.d. from the empirical P(W | p) of the same corpus (estimated
  on the same primary slots), keeping line lengths. This preserves the
  position-word association and destroys any dependence beyond it; in population
  `I(X;Y|C) = 0` under this model. `CMI_adj = CMI_obs - mean(CMI_surr)`;
  `p_pos = (1 + #{CMI_surr >= CMI_obs}) / (B+1)`;
  `MI_pos = mean(MI_surr) - mean(MI_shuf)` (dependence induced by position).
- Identity used as a consistency check: in population
  `Delta_MI = MI_pos + CMI_adj`; `share_adj = CMI_adj / Delta_MI`.

## Pre-registered decision rule (word level, C = both position classes)

Evaluated per corpus, primary endpoint ZL:
- **POSITION-MEDIATED**: `CMI_adj <= 0.02 bits` AND `share_adj <= 0.20`.
- **PARTIALLY POSITION-MEDIATED**: not the above AND `share_adj <= 0.50`.
- **NOT POSITION-MEDIATED**: `share_adj > 0.50`.
- If `Delta_MI <= 0.01 bits` the share is undefined and only the absolute rule
  applies.
Secondary (reported, not decisive): `p_pos <= 0.01` means a residual above the
position-only model is statistically detectable; `p_pos > 0.01` means the
residual is consistent with the position-only model.

The same rule is applied to the glyph-boundary level (E1 statistic) and to the
Latin control; for Latin the question is whether position in the typographic
line explains its (much smaller) dependency.

## Expected outcomes (stated before results)

- If the Voynich dependence is line mechanics (verse-like edge effects), CMI_adj
  for ZL should be near zero and share_adj near 1.
- If it is syntax-like or a copying process that ignores position, share_adj
  should be small and CMI_adj should stay far above zero.
- Latin prose has real syntax; position should explain only part of its MI.

## Controls and sensitivity analyses

1. IT replication of everything (different transcription).
2. NAIBBE (cipher) and TIMM (generator) as secondary controls.
3. Latin re-wrapped to ZL-like line lengths (same seeded length sequence), to
   test whether the Latin result is an artefact of its typographic line breaks.
4. Vocabulary thresholds (>= 2, >= 20, full) for the word-level MI.
5. CMI given position of i only, and of i+1 only, to see which side carries the
   conditioning.
6. Per-cell CMI contributions (which position pairs keep residual dependence).
7. Robustness line set n >= 2.

## Multiple comparisons

One primary endpoint (ZL word-level share). All other corpora/levels are
secondary and reported as such; a secondary result is called "replicated" only
if it agrees in direction and significance with the primary at p <= 0.01.

## Files

PRE-REGISTRATION.md (this file), REPORT.md, src/ (code), data/ (copies of the
read-only corpora plus this workstream's outputs).
