# C5 Schwartz - PRE-REGISTRATION

Workstream C5 (known-generator replication: Schwartz 2026 writing procedure), wave 3, Voynich assault.
Registered 2026-12-16 14:40 Europe/Ljubljana, **before any generated corpus existed and before any outcome statistic
(S_dep, S_edge, hapax rate) was computed on any corpus**. Only the calibration targets (token/type ratio and mean
word length of ZL, section 1) had been read at registration time; they are inputs to calibration, not outcomes.

## Question

Schwartz (2026, "How the Voynich Manuscript was written", self-archived preprint, AI-assisted, unreviewed; known to
this project only second-hand via VEILLE) proposes a keyless writing process: scribes **reuse their own words**,
**copy a recent word**, and **forge new words from letter habits**. Does an implementation of that procedure, with its
parameters calibrated to the Voynich token/type ratio and mean word length, reproduce the residual anomalies left by
wave 2 - **within-line word dependency** (S_dep, ZL 0.1800 bits) and **edge-glyph coupling** (S_edge, ZL 0.2400 bits) -
and the **vocabulary tail** (hapax rate)?

## Data

- ZL: `tmp/voynich-2026-12-16/ZL3b-n.txt` parsed by wave1/b1-corpus into `tokens_zl.jsonl`. Reference corpus.
  Calibration targets measured at registration: 38,718 words, 8,089 types, token/type ratio **4.7865**, mean word
  length **4.4788 glyphs**, 5,352 lines.
- IT: `tokens_it.jsonl` (EVA-T), replication only.
- Controls (read-only, from wave2/e1-bounds/data): `latin_pg218.txt` (Latin prose, Caesar), `timm_selfcitation.txt`
  (the e1-bounds Timm/Schinner-style self-citation caricature).
- Generated: 5 seeds of the Schwartz-procedure generator below, 38,718 tokens each on the ZL line-length sequence.

## Method: the Schwartz-procedure generator

At each token, one of three moves, with probabilities p_reuse + p_copy + p_forge = 1:

1. **REUSE** (p_reuse): draw a word from the growing lexicon, weighted by its frequency. Implemented equivalently as
   drawing a uniformly random token from the emitted history (weight = count), which makes the lexicon grow and gives
   a preferential-attachment vocabulary.
2. **COPY** (p_copy, fixed at 0.15 before calibration): take a word from the last W = 10 emitted tokens (uniform),
   then edit it: each glyph is substituted with probability e by a glyph drawn from the positional habit distribution
   of its position (first / medial / last); insertions and deletions each with probability e/4 (length kept >= 1).
3. **FORGE** (p_forge): build a new word from letter habit estimated on ZL - length from the ZL glyph-length
   distribution, first glyph from the initial-glyph distribution, then a first-order Markov chain over medial
   positions, and the final glyph from the end-glyph distribution conditioned on the previous glyph.

**Calibration.** Grid search over p_reuse in [0.50, 0.90] step 0.025 and e in {0.05, 0.10, 0.20, 0.30}, 3 seeds per
point, scored by `|log(TTR_gen / 4.7865)| + |meanlen_gen - 4.4788| / 4.4788`; the best point (mean over seeds) is
chosen. Calibration is accepted if at the final 5 seeds `|TTR_gen - 4.7865| <= 0.10` and
`|meanlen_gen - 4.4788| <= 0.05` glyphs. If calibration fails, the result is reported as a limitation, not adjusted
after the fact.

## Statistics (identical code to wave2/e1-bounds, copied vstats.py)

- **S_dep**: for adjacent word pairs in a line, A = last glyph of w_i, B = first glyph of w_{i+1}, Delta_dep =
  I(A;B) - mean(I(A;B) under within-line permutations of B), 999 permutations, bits.
- **S_edge**: for words with >= 3 glyphs, F = first glyph, L = last glyph, length bucket b = min(len, 8);
  Delta_edge = I(F;L|b) - mean under permutations of L within buckets, 999 permutations, bits.
- **Hapax rate** h: types with count 1 divided by all types, on the same filtered token stream. Also reported:
  counts of types at frequency 1, 2, 3 and the share of tokens that are hapax instances.
- Controls run through the same code: ZL, IT, LATIN, TIMM, and SHUF (a generated corpus with words shuffled within
  each line - negative control for S_dep).

## Pre-registered thresholds and decision rules

Reference values: Delta_dep(ZL) = 0.1800, Delta_edge(ZL) = 0.2400 (wave2/e1-bounds, same code).

1. **S_dep reproduced** if `|Delta_dep(gen) - 0.1800| <= 0.010` bits (between-corpus practical MDE from E1).
   **Partially reproduced** if `0.05 <= Delta_dep(gen) < 0.170`. **Not reproduced** if `Delta_dep(gen) < 0.05` bits
   (the Latin order of magnitude). Values > 0.190 classify as overshoot.
2. **S_edge reproduced** if `|Delta_edge(gen) - 0.2400| <= 0.010` bits; same three-band classification around
   0.2400. (E1 already found edge coupling generic across corpora, so this criterion is reported but not treated as
   a Voynich discriminator.)
3. **Hapax reproduced** if `|h_gen - h_ZL| <= 0.030`; not reproduced otherwise.
4. The primary value for each statistic is the mean over the 5 final seeds; a verdict also requires the rule to hold
   for at least 4 of 5 seeds individually (spread is reported as SD).
5. Overall verdict: the Schwartz procedure "reproduces the residual anomalies" only if rules 1 and 3 both pass
   (rule 2 reported separately).
6. No optional stopping, no parameter changes after this file, no dropping of controls. Any deviation is logged in
   REPORT.md.

## Predictions (falsifiable, registered)

- S_dep: predicted **not reproduced**. Copying a recent word preserves its first glyph, not the previous word's last
  glyph, and only the small adjacent-copy fraction can couple A and B; the same failure is reported by Schwartz
  himself (word-to-word link) and was measured for the Timm-style caricature (0.0055 bits).
- S_edge: predicted **reproduced or overshot**, because exact reuse/copy and a start-end Markov chain create strong
  first-last coupling, and edge coupling is generic (E1).
- Hapax: predicted **reproduced** only if the preferential-attachment lexicon plus forging lands near ZL's tail; no
  strong prior.

## Registration log

- 2026-12-16T14:40+01:00: generator specification, calibration targets and procedure, statistics, controls,
  thresholds, decision rules and predictions registered. No generated corpus exists yet; no outcome statistic has
  been computed.
- 2026-12-16T14:52+01:00: **Deviation (calibration only, logged before any outcome statistic).** The first calibration pass over the registered grid (p_reuse 0.50-0.90) could not reach the token/type target: the best point was at the boundary (p_reuse 0.50, e 0.30) with TTR 5.35 vs 4.7865 (the target needs *more* types, i.e. *less* reuse than the grid allowed). The grid was extended to p_reuse 0.20-0.60, e in {0.10, 0.20, 0.30, 0.40}. Outcome statistics, thresholds and decision rules are unchanged.
