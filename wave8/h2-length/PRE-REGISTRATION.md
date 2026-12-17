# H2 length control - PRE-REGISTRATION

Workstream H2, wave 8, Voynich assault, 2026-12-16. Written before any statistic of
this workstream was computed. No word is assigned a meaning anywhere.

## Question

Is the within-line dependency between adjacent words - E1's glyph-boundary statistic
S_dep = 0.180 bits in ZL against 0.032 in Latin, and the word-identity dependence -
a byproduct of word lengths? Two sub-questions:

1. Does conditioning on the lengths of the two adjacent words remove most of the
   dependence? (CMI at the word level and at the glyph-boundary level.)
2. Is word length itself tied to the suffix class, and is that tie stronger than in
   Latin? (I(L; S).)

## Data

Read-only sources copied into `data/`; the same cleaning for every corpus.

- ZL, IT: paragraph (P) lines of `ZL3b-n.txt` / `IT2a-n.txt` (IVTFF), tokens kept
  only if `^[a-z]{1,20}$` after lowercasing (dropped tokens keep their slot). Same
  convention as B6/B8/E1/G1.
- LATIN: Gutenberg #218 (Caesar), one line per text line, `latin_pg218.txt`.
- ITALIAN, NAIBBE, TIMM: cleaned line lists from `wave3/c4-battery/data/corpora_full.json`
  (Manzoni; Naibbe ciphertext of the Latin; Timm/Schinner-style self-citation).
  NAIBBE and TIMM are secondary controls copied from E1, not matched in size.
- GC2a (v101) is not analysed: its alphabet is not EVA-comparable (same exclusion
  as B6/B8/E1/G1).
- Primary line set: lines with n >= 5 tokens (as in G1). Robustness: n >= 2.
- A pair is two adjacent clean tokens inside a line.

## Definitions

- **Length** L(w) = number of characters of the cleaned token. Exact lengths are
  capped at 10 (`min(len, 10)`, id 0..9). **Coarse classes**: C1 = 1-3, C2 = 4-5,
  C3 = 6-7, C4 = 8+.
- **Word level**: X = word i (vocabulary pooled at count >= 5, rarer words = UNK),
  Y = word i+1. `MI = I(X;Y)`.
- **Glyph level (E1 statistic)**: A = last character of word i, B = first character
  of word i+1 (single EVA characters; multigraphs `ch, sh` are not merged, exactly
  as in G1, which reproduced E1's number as 0.186 vs 0.180).
- **Conditioned statistics**: `CMI = I(X;Y | Lx, Ly)` with (Lx, Ly) the length pair
  of the two words.
  - Primary conditioning: **coarse classes** at the word level (cells too sparse
    otherwise), **exact lengths** at the glyph level (small alphabets, cells well
    populated).
  - Sensitivity: the other variant at each level (exact at word level, coarse at
    glyph level), and the n >= 2 line set.

## Estimators and nulls

All quantities are plug-in entropies in bits from count tables.

- `Delta_MI = MI_obs - mean(MI_shuf)`, 499 within-line word shuffles
  (preserve line lengths and unigrams; B8/E1 convention).
- `Delta_CMI = CMI_obs - mean(CMI_cell)`, 199 within-cell permutations of Y:
  Y is permuted among the pairs that share the same (Lx, Ly) cell. This preserves
  each cell's marginals exactly and sets I(X;Y|C) = 0 in population. It is the
  matched null that G1 showed to be well behaved; the position-only surrogate of
  G1 was mis-calibrated and is not reused here.
- **Residual share** `r = Delta_CMI / Delta_MI` (G1 definition). **Share explained
  by length** = 1 - r. p from the 199 draws (`(1 + #exceed) / (1 + draws)`).

## Pre-registered decision rule

Applied first to the glyph-boundary level of ZL (the 0.18-bit anomaly), then to the
word level of ZL, then to every control with the same rule.

- **LENGTH ARTIFACT (length-mediated)** if `Delta_CMI <= 0.02 bits` AND `r <= 0.20`
  (length explains >= 80%).
- **PARTIALLY LENGTH-MEDIATED** if `r <= 0.50` (explains >= 50%).
- **NOT LENGTH-MEDIATED** if `r > 0.50`.
- A different verdict for ZL and IT (both transcriptions of the same text) means the
  result is transcription-dependent and is reported as not robust.

The same rule is applied to LATIN, ITALIAN, NAIBBE, TIMM as controls; the verdict for
them is descriptive (what share of *their* dependence is length-carried), not a
requirement.

## Secondary pre-registered measures

1. **Adjacent-length dependence** `I(L_i; L_{i+1})` with the 499-shuffle null, all
   corpora. If lengths are dependent between neighbours, length conditioning has a
   channel to remove dependence; if not, any reduction can only come through
   P(edge | length) marginals.
2. **Length-suffix MI** `I(L; S)`, S = last two characters of a word (all corpora;
   whole word if shorter) and, for ZL/IT only, the B6 EVA suffix classes
   (`edy, dy, aiin, ey, ol, ar, al, or, in`, else other). Report MI, H(S), H(L),
   NMI = MI / H(S), and `Delta = MI_obs - mean(MI_perm)` with 499 suffix-label
   permutations. ZL is compared with LATIN (primary comparison, as asked), with
   ITALIAN (large natural prose) and with IT.
3. **Length-edge MI**: `I(L; first glyph)` and `I(L; last glyph)` of a word, all
   corpora, to see how much a length conditions the boundary glyphs at all.
4. **Length-conditional word class**: `H(word | length)` / `H(word)` for each
   corpus (how much of the vocabulary distribution length constrains).

## Known-answer validation (required before any verdict is trusted)

Synthetic corpora built from ZL's own line structure and lengths
(`src/validate.py`, seed 20261216):

- **SYN-LEN**: draw each word i.i.d. from the empirical P(W | exact length) of ZL
  (dependence between neighbours is then entirely length-mediated by
  construction). The method must return LENGTH ARTIFACT at the word level.
- **SYN-COPY**: ZL words with a 10% copy of the previous word, otherwise i.i.d.
  from the unigram distribution (not length-mediated). The method must return
  NOT LENGTH-MEDIATED.
- **SYN-POS-LEN**: lengths drawn from a first-order Markov chain on ZL lengths and
  words drawn from P(W | length) (length chaining without any other dependence).
  The method must return LENGTH ARTIFACT.

If the validation fails, the verdict is "method not valid" and the negative is
reported as such.

## Multiple comparisons

The decision uses one primary statistic per level and corpus (glyph ZL, word ZL,
then IT replication). Controls and sensitivities are descriptive. Any claim beyond
the pre-registered rule is labelled exploratory.

## Files

`PRE-REGISTRATION.md` (this file), `REPORT.md`, `src/` (ivtff.py, h2lib.py,
analyze.py, secondary.py, validate.py), `data/` (inputs + results.json,
summary tables, logs). Seed 20261216.
