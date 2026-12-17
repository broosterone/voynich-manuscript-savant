# PRE-REGISTRATION - Q12

**Question.** In the body of a paragraph, can the place where the scribe left space be
predicted from the exact intervals of the line above? (Codex repo, `docs/PISTES.md`,
"Après l'étude 151": the mirror method stops at its control; a Zandbergen observation
at 78v.26 - the tall `f` of `fchedy` rises into the 54-px gap between `sheckhedy` and
`or` of line 25 - leads to the question.)

Written before any alignment statistic is computed on the manuscript. Design inputs
(counts of eligible sites, the 78v published coordinates) are the only numbers seen.

## Data

- **ZL 3b** transcription (Zandbergen-Landini, CC0), `tmp/voynich-2026-12-16/ZL3b-n.txt`,
  used for line identity, prose type `P`, and paragraph markers (`@`/`*` start,
  `+` continuation, `=` end).
- **Ryan Allen glyph map**, snapshot 2026-11-22, archive
  `glyph-map.zip`, SHA-256 `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e`
  (verified on download; CC BY 4.0). `words.tsv` gives every word's ink box, `letters.tsv`
  every letter's ink box, in pixels of the Yale full-size JPEG.
- Integrity check already passed: for 78v.25/26 the map gives sheckhedy ink end 2254,
  or ink start 2308 (54-px gap) and `f` centre 2263.0, exactly the published numbers.

## Definitions (fixed)

- **Line**: a ZL locus (page, line number). A line is usable if all its words come from
  a single image (lines assembled from several photos are dropped).
- **Prose line**: IVTFF text type `P`.
- **Site**: one letter whose `letters.tsv` EVA name is exactly `k`, `t`, `p` or `f`
  (ligatures such as `c+t+h` are excluded), on a line L with marker `+` (continuation,
  i.e. in the body of a paragraph), whose neighbours L-1 and L+1 are prose lines.
  Site abscissa x = (x0+x1)/2 of the letter's ink box.
- **Documented run of a neighbour line A at x**: a maximal run of words of A with
  consecutive ZL word indices and inter-word gaps <= 77 px (a wider interval is an
  interruption: drawing, margin, missing box), such that the run starts at ink_x0 <= x-55
  and ends at ink_x1 >= x+55. Same image as the site. Otherwise A is not documented at x.
- **Blank presence** B_A(x): fraction of [x-10, x+10] covered by the inter-word blanks
  (ink end of word i to ink start of word i+1, width clipped to >= 0) of the documented run.
- **Precision** P_A(x) = B_A(x) - [B_A(x-45) + B_A(x+45)]/2 (local baseline: a line with
  many short words has blanks everywhere and this subtracts that).
- **Site contrast** D = P_{L-1}(x) - P_{L+1}(x). D > 0 means the tall letter sits under
  the blanks of the line above better than under those of the line below.

## Primary test

- Include every eligible site (no exclusion by trust level). 7,615 sites on 191 pages
  are eligible (design input).
- Page score S_p = sum of D over the sites of page p. Primary statistic
  T = sum_p S_p, standardised Z = T / sqrt(sum_p S_p^2).
- **Null**: whole-page sign flips, 9,999 permutations (seed 20261216). Two-sided
  p = (1 + #{|Z_b| >= |Z|}) / 10,000.

## Decision rule (fixed)

- **ALIGNED** if p <= 0.01, Z keeps its sign in every leave-one-page-out computation,
  and the sign agrees in both Currier-language groups A and B (each restricted to its
  own pages; no test, just agreement).
- **NO ALIGNMENT** if p > 0.05 and the calibration below gives power >= 0.80 at
  r = 0.25. This closes Q12 negatively for this mechanism: the scribe did not shift
  lines to fit tall letters under the blanks above at the scale a 25%-of-lines
  mechanism would produce.
- **INCONCLUSIVE** otherwise (including a power failure), in which case Q12 stays open
  with the measured limit reported.

Direction is reported from the sign of Z: Z > 0 = above preference (tall letters fit
under the line above's blanks), Z < 0 = below preference.

## Calibration (power gate)

Mechanism model (same family as study 152): for each simulation, each line with at least
one site is shifted as a whole by delta in {-36,-24,-12,0,12,24,36} px; with probability
r the delta maximising the mean P_{L-1} of its sites is chosen, otherwise a uniform
random delta. 1,000 simulations per r in {0, 0.25, 0.5}; the same 9,999 sign-flip
scheme (1,000 flips for speed inside a simulation). Power(r) = fraction of simulations
with p <= 0.01. The r = 0 simulations must reject at about 1% (uniformity check).
Minimum r with power >= 0.8 is reported.

## Secondary analyses (reported, not decisive)

1. One-sided p for above preference.
2. All-word sites: every word start instead of tall letters (same machinery), as a
   measure of general vertical registration of spacing.
3. Robustness: exclude sites whose word reading appears in either neighbour line;
   exclude sites whose tall letter comes from trust `auto`; restrict to owner-traced
   or owner-answered letters.
4. Adjacency decay: the same site set compared at distance d = 2 and 3 (L-d vs L+d).
   Local registration predicts |Z(d=1)| > |Z(d=2)|, |Z(d=3)|.
5. Descenders: split sites by whether a letter y, p, q (descender) of the above line
   overlaps the [x-10, x+10] band. Descriptive only.
6. Gap-to-gap: mean distance from each blank centre of L to the nearest blank centre
   above minus below.

## Interpretation limits (stated now)

A positive result shows horizontal registration between adjacent lines, not intent,
chronology or a reading. A negative result bounds this mechanism, not every possible
use of the line above (e.g. descender avoidance is a different mechanism with the same
geometry). Coordinates are the map's automatic ink boxes, not an independent
segmentation; the trust distribution of the sites is reported. No word is given a
meaning.
