# PRE-REGISTRATION - P 17-signature

Workstream P 17-signature, wave 11, Voynich assault, 2026-12-16.
Written **before** the full battery was run (only a smoke test of the metric
code on ZL, to check it executes, was run before this file; no cross-corpus
value was inspected).

## Question

Gap from PR #8 (JF10R/voynich-research -> alxbouchard/voynich-research): a
17-signature out-of-sample bench was used to compare generators and ciphers
against the Voynich. Which of the 17 signatures actually discriminate the
Voynich text from natural language and from cipher/generator controls, and
where does the Voynich fall on each?

## Source of the signature set

PR #8 ("Veille : référencer le banc dual ZL/IT, les seuils anti-apophénie et
les tests de super-unicité", https://api.github.com/repos/alxbouchard/voynich-research/pulls/8)
describes exp16/exp17: "sur 17 signatures hors-échantillon (Currier B)".
The 17 sub-metrics are the keys returned by `evaluate_14_metrics` in
`JF10R/voynich` commit `648004d`, `experiments/exp04_bimodal_scribe_benchmark.py`
(17 sub-metrics across 14 criteria; also used verbatim by exp16).

The 17 signatures (definitions unchanged; see `src/vmetrics.py`):

1. `1_immed_rep_ratio` - adjacent identical word pairs / expected under within-page word shuffles.
2. `2_adj_edit12_excess_pp` - adjacent pairs with Levenshtein <= 2, excess over shuffle, percentage points.
3. `3_intra_line_seam_bits` - MI(last glyph of w_i ; first glyph of w_{i+1}) within lines, minus 6-shuffle mean.
4. `4a_post_break_q_after_y` - P(next word starts with q | previous word ends with y) at a break.
5. `4b_pre_break_len_diff` - mean length of pre-break words minus mean length of mid-line words.
6. `5_line_start_dys_rate` - fraction of line-initial words starting with d, y or s.
7. `6a_full_line_last_len_diff` - mean length of full-line final words minus mid-line words.
8. `6b_line_end_m_rate` - fraction of full-line final words ending in m.
9. `7_peeled_core_lag1_bits` - lag-1 MI of peeled word skeletons (top-16), minus seam-bucket shuffle mean.
10. `8_mean_word_len`.
11. `9_char_cond_entropy_bits` - H(next char | previous char) over ^word$ strings.
12. `10_type_token_ratio`.
13. `11_hapax_type_share`.
14. `12a_hollow_mid_6_20_share` - token share of types with 6-20 occurrences.
15. `12b_core_gt20_share` - token share of types with > 20 occurrences.
16. `13_hapax_mid_to_edge_ratio` - hapax rate mid-line / mean of start and end rates.
17. `14_cross_half_type_exist` - fraction of evaluated-half types also present in the other half's vocabulary.

## Data

All corpora are the tokenized line lists of
`wave3/c4-battery/data/corpora_full.json` (read-only), which were built from
`ZL3b-n.txt` / `IT2a-n.txt` (paragraph loci, EVA tokens), the verified
Naibbe ciphertext, the Timm self-citation caricature, Caesar's Gallic Wars
(Gutenberg pg218, Latin) and Manzoni's I promessi sposi (Gutenberg pg45334,
Italian).

- Targets: **ZL** (EVA-) and **IT** (EVA-T), the two Voynich transliterations.
- Controls: **LATIN**, **ITALIAN**, **NAIBBE** (Naibbe verbose homophonic ciphertext),
  **TIMM** (Timm/Schinner-style self-citation generator).
- Order null: **SHUF** = every corpus with its words shuffled within each line
  (seed 20261216), plus the pre-existing `SHUF_V` corpus as a cross-check of
  the ZL shuffle.

## Design (fixed now)

1. **Equal size.** Every corpus is cut to **N = 11,500 tokens** by keeping whole
   lines at a fixed stride over the corpus (deterministic, no RNG; final line
   truncated). 11,500 is the largest N available to every corpus (Naibbe has
   11,554 tokens).
2. **Layouts.**
   - Primary `zl`: the ZL line-length sequence of the sampled ZL lines
     (1,358 lines, mean 8.47). Every corpus is rewrapped into it (lengths
     cycled if needed). ZL keeps its own sampled lines, which are exactly this
     layout. This is the documented bench situation: target in its own layout,
     controls forced into it.
   - Secondary `natural`: each corpus keeps its own sampled line structure.
     Used only as a layout-robustness check.
3. **Evaluation split.** Within each corpus, even-indexed lines form the
   vocabulary half; metrics are evaluated on odd-indexed lines (as exp04 does
   with even/odd pages). This halves the data to ~5,750 tokens per corpus.
4. **Breaks.** A break is a layout line end (the tokenized corpora keep no
   intra-line `<->` markers). Metric 4a checks the last word of line j against
   the first word of line j+1 (the natural generalization of an intra-line
   break); 4b/6a/6b use line-final words. `para_end` is unknown in the
   tokenized corpora, so every line is treated as non-paragraph-final.
   Consequences are listed under limitations.
5. **Uncertainty.** Line bootstrap, B = 100 resamples of the odd lines
   (with replacement), 95% percentile CI. The internal 6 shuffles of metrics
   1-3 and 7 are kept in every bootstrap draw.

## Decision rules (fixed now)

- **Discriminative (primary rule).** Signature s is discriminative iff
  (i) both ZL and IT lie strictly outside [min, max] of the four controls
  {LATIN, ITALIAN, NAIBBE, TIMM}, on the same side, and
  (ii) the 95% bootstrap CIs of ZL and of IT do not overlap the 95% CI of any
  of the four controls.
- **Suggestive.** Condition (i) only.
- **Non-discriminative.** Condition (i) fails (Voynich inside the control range
  on at least one of ZL/IT).
- **Pass count.** Number of signatures (out of 17) for which ZL (resp. IT) is
  inside the control range. Reported as `k/17`, mirroring PR #8's "11/17".
- **Voynich position.** For each signature: rank of ZL and of IT among the six
  values (ties averaged), direction (ZL above/below the control median), and
  the number of controls strictly between ZL and IT.
- **Profile distance.** Each signature is z-scored across the six corpora
  (mean and sd over all six values); Euclidean distance from each corpus to ZL,
  to IT, and to the midpoint of ZL and IT. Used only to rank similarity.
- **Order sensitivity.** For signatures 1, 2, 3, 7 a corpus value is called
  order-driven if the within-line shuffled version changes it by more than
  half the distance to zero (|v_shuf - v| > 0.5 |v|).

No signature is added, removed or redefined after seeing results. All 17 are
reported, including the ones that fail to discriminate.

## Pre-registered expectations (do not affect the rules)

- 1, 2, 3, 7 should be ZL-high relative to all controls and should collapse
  under SHUF (Voynich word-order structure).
- 9 (char conditional entropy) should be ZL-low; NAIBBE is expected near ZL
  because verbose ciphers are known to lower char entropy.
- 10 should be ZL-low and 11 ZL-high if the Voynich vocabulary is unusually
  hapax-heavy.
- 4a, 4b, 5, 6a, 6b are layout/language dependent and may discriminate without
  being meaningful.

## Limitations (known now)

- The four-control ensemble is small; "outside the range" is a rank criterion,
  not a significance test.
- The 17 signatures are correlated; counting them as 17 independent passes
  would overstate evidence (as in PR #8).
- Size-dependent signatures (10, 11, 14, 12a/b) depend on the equal-size cut.
- `peel_skeleton` is defined on EVA glyphs; applying it to Latin/Italian
  orthography is a documented adaptation, not the original intent.
- Currier B is not separated in the primary run; it is reported as a
  secondary check if time permits.
