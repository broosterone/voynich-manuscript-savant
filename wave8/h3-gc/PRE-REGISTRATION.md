# H3 GC replication - PRE-REGISTRATION

Workstream H3 (GC replication of the Wave 7 position analyses), wave 8, Voynich
assault, 2026-12-16. This document is written before any GC statistic is
computed. Folder: `wave8/h3-gc/`.

## Question

Do the Wave 7 verdicts of **G1** (position-mediated dependence) and **G3**
(positional generator null) hold on `GC2a-n.txt` (v101 alphabet)?

- G1 (wave7/g1-position-dependence): the within-line dependence at the
  word-boundary (`S_dep` = 0.186 bits in ZL) is **NOT POSITION-MEDIATED**
  (share of dependence left after conditioning on position-class pairs 0.95 at
  the word level, 1.05 at the glyph level).
- G3 (wave7/g3-positional-null): a generator that draws each word independently
  from its position distribution (first / middle / last) does **not** reproduce
  the within-line MI: ZL observed 0.1728 bits vs POS -0.0030 bits ->
  **UNDER-EXPLAINED**.

No word is assigned a meaning anywhere.

## Data

Read-only shared inputs, copied into `data/`:
- `GC2a-n.txt` (v101, md5 0f61fb8a... per C6), `ZL3b-n.txt` (EVA-, control).
- Glyph equivalence table: `v101_equivalence_table.csv` and
  `v101_map_raw.json`, learned by C6 (wave4/c6-robustness) from the parallel
  text of ZL and GC (5,366 shared loci; merge-aware monotone alignment, one
  v101 character may consume 0-3 EVA glyphs; 54 entries: 28 confident,
  3 ambiguous, 23 rare).

## The v101 -> EVA mapping (documented, with its known limits)

Applied per token, character by character, concatenating the EVA strings
(unmapped characters are dropped, empty tokens removed). This is exactly C6's
procedure. Validation (C6, same loci, token-to-token): GCmapped vs ZL exact
token lists 30.9%, mean token Dice 0.7882; the ZL-IT reference ceiling is 47.9%
and 0.8546. Ambiguous entries: `9` = y (87%, really y/ey/dy), `8` = d (93%,
really d/e), `A` = o (71%, really o/a), `C` = e (100%). Ambiguity can only
dilute a real effect, not create one, but it can change the size of a statistic.

Unmapped v101 characters in P-type lines: 368 of 140,940 character occurrences
(0.26%; most frequent `W` 73, `E` 39, `&` 31). Their tokens lose those
characters in the mapped variant.

## Variants (fixed now)

| id | corpus |
|---|---|
| ZL | ZL3b-n.txt EVA-, **control**: the pipeline must reproduce G1/G3's published ZL numbers |
| GCm | GC mapped to EVA through the C6 table, **primary** variant (same alphabet units as ZL/IT, directly comparable to the Wave 7 verdicts) |
| GCn | GC native v101, **secondary** variant (no mapping loss; v101 characters are the glyphs) |

Token cleaning:
- ZL and GCm: G1/G3's EVA filter `^[a-z]{1,20}$` after lowercasing (ZL is
  already lowercase; mapped EVA is lowercase).
- GCn: v101 case is significant (A != a) and must be preserved. A token is
  clean iff it contains no `?`, no `@NNN` reference, and 1 <= length <= 20.
  Glyphs are single v101 characters (no greedy EVA multigraph matching).

Replication rule: a Wave 7 verdict replicates if the **primary** variant (GCm)
gives the same verdict as ZL. The native variant must not contradict it; if it
does, the verdict is reported as **UNCERTAIN** with both numbers. A control
failure (ZL not reproduced) stops the workstream.

## G1 - rules (identical to wave7/g1-position-dependence)

- P-type IVTFF lines; lines with n >= 5 tokens; vocabulary count >= 5, else UNK;
  C = (position class of i, position class of i+1), B6 five-class scheme.
- Statistics: word level MI = I(X;Y), CMI = I(X;Y|C); glyph level
  S_dep = I(A;B), A = last character of w_i, B = first character of w_{i+1}
  (identical code path to G1, so the comparison is apples-to-apples).
- Nulls: 499 within-line shuffles (Delta_MI = MI_obs - mean(MI_shuf)); 199
  position-only surrogates (reported, not decisive - G1 showed it is
  mis-calibrated); 199 within-position-cell permutations (Delta_CMI,
  share = Delta_CMI / Delta_MI, p = (1 + #{null >= obs}) / (B+1)).
- Decision rule: **POSITION-MEDIATED** iff Delta_CMI <= 0.02 bits AND
  share <= 0.20; **PARTIALLY POSITION-MEDIATED** iff share <= 0.50; **NOT
  POSITION-MEDIATED** iff share > 0.50 (share undefined if Delta_MI <= 0.01).
- Secondary, same rule: glyph level; reverse direction I(Pos; word identity)
  and I(Pos; last two characters), 199 within-line position-label shuffles;
  CMI given position of i only and of i+1 only.
- Expected (stated before results): GC is another transliteration of the same
  manuscript; the C6 experience says mapped GC is noisier but preserves the
  patterns. I expect **NOT POSITION-MEDIATED** with share > 0.5 in both levels.

## G3 - rules (identical to wave7/g3-positional-null)

- 20k sample: first complete lines with cumulative clean token count >= 20,000
  (C4 rule); single-word lines dropped; position classes first / middle / last;
  P_position estimated from the same sample; POS draws each word independently
  from P_position keeping line lengths; UNI draws from the global unigram.
- R = 200 replicates, seeds 20261216 + r; 999 permutations for the observed
  corpus, 99 per generated replicate; same statistics: MI within (primary),
  MI break, h2, H_word.
- Decision rule, margin 0.01 bits: **EXPLAINED** iff
  |Delta_POS - Delta_obs| <= 0.01; **UNDER-EXPLAINED** iff
  Delta_POS < Delta_obs - 0.01; **OVERSHOOT** otherwise.
- Secondary: full-size sensitivity (R = 50) on the full GC, as G3 did for ZL/IT.
- Expected: **UNDER-EXPLAINED**, Delta_obs of the same order as ZL (0.1-0.2
  bits) and Delta_POS ~ 0. A GC Delta_obs far below ZL's would indicate that
  the v101 segmentation weakens the effect; it would not show position effects.

## Honest-negative clause

If a GC variant fails a rule, the REPORT says so with the number in the first
sentence about it, and the verdict is downgraded exactly as the rules dictate.
Controls (ZL) are reported even when they pass. GCn and GCm are both always
reported, never merged.

