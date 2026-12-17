# PRE-REGISTRATION - Q25

Workstream Q25, wave 17, Voynich assault, 2026-12-17. This file fixes the
design, statistics, nulls, thresholds and decision rules **before** any new
statistic of this workstream is computed. The f41v part is an audit of
already-published readings (no new statistic); the vocabulary part has three
pre-registered statistics, permutation nulls, sensitivities and a power
simulation. No word is assigned a meaning anywhere in this work.

## Source question

Q25 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`alxbouchard/voynich-research`, `docs/PISTES.md` (after study 138):

> S138: keep f41v pending; a vocabulary associated with figures remains
> possible even for imagined figures.

Its two clauses are handled separately: (1) the f41v case; (2) whether the
label text carries a vocabulary associated with figure categories.

## Data

- ZL: `ZL3b-n.txt` (primary). IT: `IT2a-n.txt` (replication). GC2a (v101) is
  not used.
- Labels = IVTFF loci of text type L with qualifier in {Lf, Ln, Ls, Lz, Lt,
  Lc}, parsed with the B4 parser (`wave4/b4-label-registers/src/ivtff_ext.py`,
  copied read-only into `src/`). Qualifiers are the figure categories of the
  published category test: Lf plant fragment, Ln baigneuse, Ls star, Lz
  zodiac figure, Lt other bath detail, Lc container. L0 and other labels are
  excluded.
- Published inputs reused read-only: `resultats.json` of the category test
  (research/2026-11-18-legendes-repetitions), `yale_lectures.csv` and
  `yale_strates.csv` of study 138, plus the RAPPORTs and PROTOCOLE of studies
  137 and 138 and of the 2026-11-17/18 label studies.
- Nothing outside `wave17/q25/` is modified.

## Part 1 - f41v (audit, descriptive)

I verify the published f41v votes (leaf, tip) in `yale_lectures.csv` and the
strata counts in `yale_strates.csv`, and recount the informative primary set
(one face per folio). Decision rule fixed in advance: f41v can matter to
study 138's transfer decision only if scoring its top zone would bring the
informative set to the pre-registered minima (>= 24 pairs, >= 5 faces in
each leaf class, >= 5 in each termination class, gap >= 20 points,
p <= 0.025, direction kept when each bifolium is removed). If the D-leaf
class stays below 5 even with f41v scored, the verdict is that f41v cannot
change the decision and the missing item is more D-leaf faces, not f41v's
top rating. A fresh blinded re-rating is the only way to score f41v itself;
it would have to be a new, separately pre-registered exercise, and the audit
will state this rather than reusing the old votes.

## Part 2 - vocabulary associated with figure categories (new tests)

### Statistics (per transcription)

Occurrences are the label loci above; an occurrence has a page, a category c
and a token list W (cleaning and tokenisation of the B4 parser, '?' kept inside
tokens).

- **A - whole-label cross-page prediction** (the published rule, extended to
  multi-word labels). For each occurrence i on folio f: remove every
  occurrence of f from the evidence base (published leave-one-folio-out
  convention). Each other folio q gives a voice to each category c in which
  any token of W_i is attested on q. If one category has strictly more voices
  than every other, it is the prediction; otherwise abstain. Statistic
  A = number of correct predictions (secondary: correct minus wrong).
- **B - token-level association.** Statistic I(C;T), the mutual information
  in bits between category and token over all token occurrences.
- **C - affix sharing.** For each occurrence, text = concatenation of its
tokens; affix set = prefixes and suffixes of lengths 2, 3, 4 (an affix equal
  to the whole text is dropped). Statistic C = sum over affixes a and
  categories c of C(n_ac, 2) minus the same sum restricted to pairs on one
  page (cross-page pairs only), where n_ac counts occurrences carrying a in
  c.

### Null and permutation

Primary null N1: within each page, uniformly permute the category labels
among that page's occurrences (word sets stay with their occurrence). The
whole pipeline, including the folio-out evidence base of A, is recomputed for
each permutation. 9,999 permutations, seed 20261217, one-sided
exact-style p = (1 + #{perm >= obs}) / (1 + 9999).
Sensitivity N2 (S4): within-folio permutation, the published convention.

### Thresholds

Per transcription alpha = 0.05/3 = 0.0167 (three statistics). A **claim**
requires p < 0.0167 in both ZL and IT (the project's replication rule); one
transcription only is suggestive. Direction: higher than the null for A, B, C.

### Pre-declared sensitivities

- S1: single-word labels only (the published subset shape).
- S2: tokens without '?'.
- S3: IT instead of ZL is the replication, not a sensitivity (already in the
  threshold rule).
- S4: within-folio null N2.
- S5: B on token types attested on at least 2 pages only.

### Controls

- C0: exact reproduction of the published 445-label test from
  `resultats.json` with the same rule: expected 9 correct and null mean
  14.22 (published values), 999 permutations, seed 68075. My implementation
  must reproduce the per-location predictions and outcomes of the published
  JSON.
- C1: calibration. Planted fraction q = 0: 200 replicates, 499 permutations
  each; the fraction with p < 0.05 is reported (expect about 5%).
- C2: positive control. Planted fraction q = 1: must give the permutation
  floor for B and C, and a minimal p for A (one replicate).

### Power analysis

Target category Lf (largest category that shares pages with another
category). Marker M = the first of ['qokedy', 'qokeedy', 'qokaiin',
'qoteedy', 'qokeeedy'] that occurs in neither ZL nor IT as a token. For a
planted fraction q, sample q * n_Lf Lf-occurrences uniformly and append M to
their token list. Grid q in {0.02, 0.05, 0.10, 0.20, 0.50, 1.0}, 100
replicates, 499 permutations, seed 20261218; power = fraction with p < 0.05.
For A, power is reported only at q = 1 (one replicate) because A is slow.
This bounds what shared vocabulary the label inventory could detect.

## Decision rule for Q25

- If no statistic reaches the claim level in both transcriptions: Q25 is
  recorded as not identifiable with the current label data; the report
  states the exact bound from the power analysis and the exact missing data.
- If a statistic reaches the claim level and survives S1, S2, S4 and S5: it
  is reported as a candidate figure-category vocabulary association, with
  what would confirm or refute it.
- In both cases the f41v verdict from Part 1 stands independently.

## Amendments (each written before the affected result was computed)

- **A1, 2026-12-17, before any power result.** The marker rule of the power
  section (first of five EVA candidates absent from ZL and IT) selects
  nothing: all five occur in both transcriptions as prose tokens. The marker
  is therefore the synthetic string `qqq`, which occurs in neither
  transcription (checked as a data fact). The plant is otherwise unchanged.
