# PRE-REGISTRATION - Q19: the f115r abstention and the two Davis sign expansions

Workstream Q19, wave 13, Voynich assault, 2026-12-16. Folder
`wave13/q19-abstention-f115r/`. Written **before** any confirmatory statistic
was computed. No word is assigned a meaning anywhere in this work.

## Question and sources

Q19 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`alxbouchard/voynich-research`, `docs/PISTES.md` (after study 144):

> S144: respect the abstention on f115r; the two Davis sign expansions require a
> prediction outside their immediate neighbourhood.

Sources read (fetched copies in `data/`):

- `research/2026-12-15-main-et-encre/RAPPORT.md`, `METHODS.md`, `PROTOCOLE.md`
  (study 144: hand/ink on f115r).
- `research/2026-12-15-lettres-abregees/RAPPORT.md` (study 145: the Davis
  expansions `f = te`, `p = ke`, Latin control failed, Voynich ranking not run).
- L. F. Davis, *Voynich Paleography*, CEUR-WS Vol-3313, keynote2 (2022),
  sections 5.1-5.2. The claim tested here is hers, not the repository's.

## Disclosure of exploratory work done before this file

Before writing this pre-registration I inspected, without computing any endpoint
statistic: corpus token and character counts; the next-character distributions
after `f p t k te ke`; the f115r line counts and hand markers. These counts only
fixed feasibility and parsing. No Delta statistic (Part B) and no change-point
LLR (Part A) had been computed when this file was written.

## Part A - f115r: respecting the abstention

### Facts to be checked (descriptive, not a new attribution)

- ZL3b and IT2a both have **45 P0 lines** on f115r; ZL has 13 paragraph starts.
- Both editions mark `<@H=2>` on line 1 and `<@H=3>` on line 13, i.e. a
  boundary after line 12. These tags are editorial and repeat Davis's
  attribution; re-reading them is not an independent control.
- Study 144 (image-based) measured line contrast medians G(1-12) = 131.2,
  M(13-18) = 132.2, D(19-30) = 91.7 (0-255 grey); its shape-based hand
  classifier **failed its pre-registered control** (42/62 and 42/62 image,
  43/62 and 39/62 pixels, against 44/62 required per position), so it abstained
  on naming the hand of lines 13-18. The geometric analysis found that the same
  155 of 273 box centres lie before the limit under both a sudden and a
  horizontal profile, so that split alone cannot decide.

### Pre-registered text-only test

- **Data**: f115r P0 lines, ZL3b primary (45 lines), IT2a replication.
- **Features per line**: EVA units, `ch` and `sh` counted as one unit each, all
  other characters counted singly; words parsed as in Part B.
- **Statistic**: for boundary b, the multinomial log-likelihood ratio of a
  two-segment model (lines 1..b, b+1..45) against one segment,
  `LLR(b) = sum_seg sum_c n_sc log(p_sc / p_c)`. Same degrees of freedom for
  every b (the model has one free multinomial per segment), so b values are
  compared directly.
- **Null**: 2000 random permutations of the 45 line vectors. p(b) = fraction of
  permutations with `LLR_perm(b) >= LLR_obs(b)`; likewise for the maximum over
  b in 5..40.
- **Candidate boundaries**: b = 12 (Davis) and b = 18 (Timm's colour
  observation), fixed in advance.
- **Positive controls**: (i) splice f115r lines 1-12 with 12 P0 lines of a
  Currier-A page (strong change of language); (ii) splice f115r lines 1-12 with
  12 P0 lines of another Currier-B page of the same section (weaker change).
  The test must flag the known splice for (i); (ii) calibrates power for a
  subtler change.
- **Decision rule**: if p(12) > 0.05 and p(18) > 0.05, the text features do not
  resolve the boundary and the abstention stands for text-based evidence. If a
  boundary is significant, it is reported as a weak, confounded indication
  (language, topic and paragraph structure can change line profiles) - never as
  a hand attribution.
- **Image data that would be needed** for the image part: the Yale IIIF
  full-resolution JPEG of f115r (oid 1006274) or the seven crops of
  `PHOTOS.md`; the pinned Ryan Allen glyph-map archive (22 Nov 2026, SHA-256
  `d0b9bf0b...`) for letter rectangles; and the per-rectangle photometry and
  shape-classifier training material of study 144 (`density144.py`,
  `pages144.py`, `PENDIGITS`).

## Part B - the two Davis expansions

### Hypotheses

- **H_f**: EVA `f` is an abbreviation of the two signs `t` then `e`.
- **H_p**: EVA `p` is an abbreviation of the two signs `k` then `e`.

Davis's supporting evidence is local: the set of glyphs allowed after `f`/`p`
resembles the set after `te`/`ke`, `fe`/`pe` are absent, and corollary
trigram rules forbid double gallows. **None of these local facts is used as the
test.**

### Prediction outside the immediate neighbourhood

If `f` expands to `te`, then in a word `u f c1 c2 s` the character `c2`
(two positions after the glyph, i.e. beyond the immediate neighbour `c1`) is
predicted by the context ending in `e`, `(e, c1)`, not by the bare gallows
context `(t, c1)`. Under H_f the first context is the true one; under
"f is just t" the second is. The same holds for `p` with `ke` vs `k`.

### Data and parsing

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL, EVA) primary;
  `IT2a-n.txt` (IT, EVA-T) replication. GC2a excluded: v101 alphabet, not
  EVA-comparable.
- P0 lines only. Tags removed; `{...}` and `[...]` alternatives removed;
  `,` treated as a word separator (as in earlier waves). Words kept only if
  they match `^[a-z]+$` after cleaning.

### Model and cross-validation

- Interpolated trigram over characters with Witten-Bell smoothing
  (trigram -> bigram -> unigram), words padded with `^` (start) and `$` (end).
  No parameter is tuned on the data.
- Two folds by page, alternating in manuscript order. Every evaluated occurrence
  is on a held-out page. The model is trained on words that contain neither `f`
  nor `p`.

### Primary endpoint

For glyph g (f or p), each occurrence with at least two following characters in
its word gives `delta = log P(c2 | e, c1) - log P(c2 | x, c1)` with x = t for f
and x = k for p. `Delta_g` is the mean over occurrences.

References measured with the same formula and folds:

- positive controls: `Delta_te` at natural `te` occurrences and `Delta_ke` at
  natural `ke` occurrences;
- negative controls: `Delta_t` at `t` occurrences, `Delta_k` at `k`
  occurrences;
- null references: the same statistic for `c d o a h l r s y q`.

Uncertainty: page-level bootstrap, 2000 resamples (pages resampled, all their
occurrences kept). 97.5% intervals for the two primary tests (Bonferroni over
two hypotheses), 95% for controls.

### Controls

1. **Positive controls pass** if `Delta_te > 0` and `Delta_ke > 0` with 95%
   interval excluding 0. If one fails, the corresponding test is declared
   uninformative.
2. **Synthetic Davis world**: in a copy of the corpus, replace 50% of `te`
   occurrences by `f` and 50% of `ke` occurrences by `p`, then run the identical
   pipeline. Gate: the recovered `Delta_f` and `Delta_p` must be > 0 with 95%
   interval excluding 0. If this fails, the pipeline cannot recover a true
   expansion and no conclusion about Davis is drawn.
3. **Permutation of c1**: shuffle the immediate neighbour among occurrences of
   the same glyph (1000 permutations) and recompute Delta. Report the p-value.
4. **Negative controls**: report `Delta_t`, `Delta_k`; no strict gate, but a
   strong positive value would signal a general bias of the e-context that
   must be subtracted when reading the primary result.

### Decision rule

- **Power**: draw `n_f` occurrences with replacement from the natural `te`
  delta distribution, compute the 95% normal interval; power is the fraction of
  1000 draws whose interval excludes 0. Same for p with `ke`.
- **Support for H_f**: `Delta_f > 0`, 97.5% interval excludes 0, and
  `Delta_f >= 0.5 * Delta_te`. Analogously for H_p with `Delta_ke`.
- **No support at the pre-registered effect size**: power >= 0.8 and the upper
  97.5% bound of `Delta_f` < `0.5 * Delta_te` (analogously for p).
- **Otherwise**: indeterminate; abstain.

### Secondary endpoints (descriptive)

- Delta split by word-initial vs word-medial occurrences.
- Immediate-neighbour table: next-character distributions after `f p te ke t k`
  (this checks Davis's local claim on frequencies; it is not the test).
- Word-position profile: share of occurrences at word start, middle, end for
  `f p te ke`.

## Deviations

Any deviation from this plan (exclusion, bug fix, extra test) will be listed in
a "Deviations" section of REPORT.md with its reason. Results are reported with
numbers whether positive or negative.
