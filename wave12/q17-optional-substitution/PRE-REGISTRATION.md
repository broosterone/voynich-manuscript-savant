# Q17 - Optional substitution: can the space identify the right counterpart? (pre-registration)

Workstream Q17, wave 12, Voynich assault, 2026-12-16. Folder
`wave12/q17-optional-substitution/`. Written before any blank-related statistic was
computed. No word is assigned a meaning anywhere in this workstream.

## Question and source

Open question Q17 of `alxbouchard/voynich-research` (entry in
`wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`):

> S146: an optional substitution between two graphies should leave a precise loss in
> the replaced graphy; can the space identify the right counterpart among competitors
> on known witnesses?  (docs/PISTES.md, after study 146)

Context fetched from the Codex repo: `docs/PISTES.md`;
`research/2026-12-15-blanc-au-dessus/RAPPORT.md` (study 146: on first lines of
paragraphs, where the line above ends predicts the choice `p f` vs `k t` and the
crossbar height); `research/2026-12-15-contrepartie/RAPPORT.md` and `PROTOCOLE.md`
(study 147: on simulated known witnesses, its test missed the imposed substitution in
more than half of trials - 463/1000 with the detection gate at 800 - and its four-
competitor identification gave 0, 199, 13 and 604 correct out of 1000 against a gate
of 800; both gates failed and nothing was classified on the manuscript).

Q17 asks whether the counterpart can be identified at all. We re-ask it on ZL/IT with a
text-measurable space proxy, a pre-registered identification score and explicit gates.

## Data

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL, EVA-) - primary corpus.
- `tmp/voynich-2026-12-16/IT2a-n.txt` (IT, EVA-T) - replication corpus.
- GC2a not used (not EVA-comparable; task scope is ZL/IT).
- Parsed with the wave8/h1 IVTFF parser (copied to `src/ivtff.py`). Page order and line
  order are the file order. `$H` (hand) metadata is read per page.

### Population

- Paragraph-text lines: locus meta beginning with `@P`, `+P`, `*P` or `=P`.
- An **interior paragraph start** is a line whose raw text contains `<%>` and whose
  immediately preceding line in the same page is a paragraph-text line. Starts at the
  top of a page, and starts preceded by a label/drawing line, are excluded.
- Only tokens matching `^[a-z]{1,20}$` are used for length and family counts; a line
  containing any other token keeps its other tokens (no token is repaired).
- Line width metric: sum of token lengths + one unit per word gap (spaces are ink).

## Space proxy (text-based; study 146 needed pixels)

- `W_page` = 90th percentile of paragraph-text line widths on the page.
- For an interior paragraph start, `prev` = width of the preceding line.
- `s_line = max(0, W_page - prev)` in character units: estimate of the width of the
blank left by the previous paragraph above the new line.
- A character at position `x` in the start line (0-based, counting clean-token lengths
and spaces) is **clear** (`c = 1`) if `x > prev` (it lies to the right of the end of
the ink above, matching study 146's `dégagé` class), else **covered** (`c = 0`).
`s_line` is used for the placebo and effect-size wording; the covariate uses `prev`
directly. Uniform character width is assumed - a declared limitation (EVA `i` is
narrower than `ch`).

## Family and counts

The family is `F = {k, t, p, f}` - the four gallows signs of study 146 (two-legged `k,
t`, one-legged `p, f`). Every occurrence of these characters in the start line is
counted, in the clear or covered bucket according to its position. Family totals per
line are preserved (a substitution does not change how many gallows the scribe wrote
- that is the 'precise loss' constraint).

## Identification score

For a line `i` and bucket `c`, let `n_icj` be the count of family member `j` and `N_ic`
the total. Candidates are the 12 ordered pairs `(A,B)`, `A != B`. The model for one pair
is the multinomial

    share(j | c) proportional to theta_j * exp(beta * c * (1[j=A] - 1[j=B]))

`theta` = family shares estimated on the training folds (plug-in, no smoothing); `beta`
is a single scalar fitted on the training folds by 1-D Newton. The score of a pair is
the **held-out log-likelihood** summed over the test folds minus the held-out
log-likelihood of the null model (`beta = 0`, same `theta`). Folds: 5 folds, lines
grouped by page (a page is never split), pages assigned round-robin in page order.

Decision: choose the pair with the largest held-out gain `dLL`; if that gain is below
the margin, **abstain**. The sign of the fitted `beta` names the gainer.

Margin: **dLL >= 4.6 nats** (likelihood ratio ~100). Sensitivity at margins 2, 3, 5, 8.

## Known witnesses (simulations)

For each scenario, 1000 replicates. Each replicate reuses the real lines' family
totals `N_ic`, real bucket structure and real `s_line`, and draws counts from:

- page family shares ~ Dirichlet(theta_global * 40) (page heterogeneity);
- per line and bucket, counts ~ Multinomial(N_ic, shares adjusted by the scenario).

Scenarios:

- `S0` null: no substitution.
- `S1..S12`: one ordered substitution `A gains from B` for each ordered pair of F,
  with the A:B odds ratio equal to **9** between covered and clear (study 147's
  factor nine).
- `S13` two-gainer (descriptive): `p` gains from `k` and `f` gains from `t`, odds 9.
- `S14` family-wide gain (control): all family shares multiplied by 4 - the family
  composition is unchanged by construction, the method should abstain.
- `S15` effect-size grid (descriptive): the `S1..S12` scenarios repeated at odds
  ratios 2, 3 and 5, to map identifiability against effect size.
- `S16` label-permuted control: the real counts with family labels permuted within
  each bucket, so any pair effect is destroyed.

### Pre-registered gates (from study 147: 800/1000 correct, 20/1000 false)

- Each directed scenario `S1..S12`: at least **800/1000 correct** (pair and direction
exact) and at most **20/1000 wrong** (abstentions are neither).
- `S0` and `S16`: at most **20/1000 wrong**; abstention is expected and not gated.
- `S14`: at most 20/1000 wrong.
- Overall: Q17 is answered positively only if all 12 directed gates pass. Partial
  results are reported per scenario, with the descriptive effect-size grid.

## Controls on real data

- `C1` placebo space: repeat the real-data run with `s_line` computed from the line
  two above the paragraph start (same page). The physical blank hypothesis predicts a
  weaker gain than the true `s_line`.
- `C2` within-page permutation of `s_line`: 999 permutations, p = fraction with best
  `dLL` at least the observed.
- `C3` ZL/IT consistency: the identified pair and gainer are compared between the two
  transcriptions (not independent witnesses, but different conventions).
- `C4` hand-3 subset (the study-146 population): repeat on pages with `$H=3`.
- `C5` margin sensitivity on the real data (2, 3, 5, 8).
- `C6` rank-transformed space (page percentile of `s_line`) instead of characters.

## Pre-registered predictions (from studies 146/147, before computing)

- `P1`: the frequent pairs (members `k, t, p`) pass the 800/1000 gate at odds 9.
- `P2`: pairs involving `f` (~6% of the family) fail the gate at odds 9.
- `P3`: on ZL real data, if any pair passes the margin, the gainer is `p` or `f`
  (study 146 found `p f` more frequent where the line above ends early); the loser
  (`k` or `t`) is not predicted.
- `P4`: `C1` placebo gain is smaller than the true-space gain.

## Decision rules for the report

- Report every gate, including failures and any negative result.
- If the directed gates fail, the real-data identification is still reported as a
descriptive exercise, clearly labelled non-confirmatory (study 147's rule: do not
classify a solution on the manuscript when the control fails).
- No reading, no plaintext, no language claim.

## Already observed before this plan (recorded for honesty)

Corpus sizes (ZL 5,385 lines / IT 5,215), numbers of interior paragraph starts (ZL
562 / IT 593 before the paragraph-text filter), the family marginal counts at those
lines (ZL k 1392, t 1009, p 875, f 220), the previous-line width distribution and the
`s_line` quantiles (median 16, q10 0, q90 33.5 chars). No association between `s_line`
and any family count has been computed.
