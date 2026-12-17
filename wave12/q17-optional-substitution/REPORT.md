# Q17 - Optional substitution: can the space identify the right counterpart?

Workstream Q17, wave 12, Voynich assault, 2026-12-16. Folder
`wave12/q17-optional-substitution/`. Pre-registration: `PRE-REGISTRATION.md`,
written before any blank-related statistic was computed. No word is assigned a
meaning anywhere in this work.

## Résumé (français)

La question Q17 (dépôt `alxbouchard/voynich-research`, `docs/PISTES.md` après
l'étude 146) demande si l'espace au-dessus d'une ligne permet d'identifier la bonne
contrepartie d'une substitution facultative entre graphies ; l'étude 147 avait
échoué à ce contrôle sur des témoins simulés (0, 199, 13 et 604 identifications sur
1000 selon le concurrent, seuil 800). Nous reprenons l'épreuve sur ZL et IT avec un
espace mesuré dans le texte (un signe est « dégagé » s'il est au-delà de la fin de la
ligne précédente), un score de substitution contraint par la perte exacte (le total
de la famille reste fixe), une validation croisée par pages et des seuils
pré-enregistrés. Sur 12 substitutions imposées (rapport de chances 9), la méthode
retrouve la paire et le sens 1000 fois sur 1000 dans les deux transcriptions, et
s'abstient 1000 fois sur 1000 sans effet. Sur le manuscrit, le meilleur score vaut
14,7 nats pour ZL et 14,7 pour IT (permutation, p = 0,001) ; la graphie qui gagne est
`f`, celle qui perd `k`, mais `p` gagne aussi (rapport de chances 1,44-1,47) et `t` ne
varie pas : le modèle à une seule paire force un choix que les données ne tranchent
pas. Limites : espace approximé en caractères, témoins simulés selon le même modèle
que la méthode, deux transcriptions d'un même document. Prochain test : refaire la
mesure de l'espace en pixels sur les scans et pré-enregistrer un modèle à deux
gagnants (`p` et `f` contre `k`).

## Question and source

Q17 of `alxbouchard/voynich-research` (entry in
`wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, source `docs/PISTES.md` after
study 146):

> S146: an optional substitution between two graphies should leave a precise loss
> in the replaced graphy; can the space identify the right counterpart among
> competitors on known witnesses?

Source context fetched from the Codex repository (`docs/PISTES.md`,
`research/2026-12-15-blanc-au-dessus/`, `research/2026-12-15-contrepartie/`):

- Study 146 ("Là où la ligne du dessus s'arrête") found on first lines of paragraphs
  that where the line above ends predicts the choice between one-legged and
  two-legged gallows: `p f` are 13.7% of `k t p f` under the ink above and 30.9%
  after its end, and the crossbar of the same letter is higher on the clear side
  (`k`: 61/72 comparisons, `t`: 27/38).
- Study 147 ("Que remplace la grande lettre ?") turned this into a compensation
  test: if free space only changes how the same content is written, occurrences
  gained under one graphy should be lost under another. On simulated worlds with
  an imposed substitution, its detection test found the expected shift of the
  short form in only **463/1000** trials (gate 800), and its four-competitor
  identification test gave **0, 199, 13 and 604/1000** correct (gate 800). Both
  gates failed and no solution was classified on the manuscript.

Q17 asks whether the counterpart can be identified at all. We re-ask it with a
text-level space proxy on ZL/IT, a constrained-substitution score and the same
800/1000 gate.

## Data

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL, EVA-) - primary; `IT2a-n.txt` (IT,
  EVA-T) - replication. GC2a excluded (not EVA-comparable).
- Population: interior paragraph starts - lines marked `<%>` whose previous line on
  the same page is paragraph text (meta `@P/+P/*P/=P`). ZL: **494 sites on 148 pages**;
  IT: **524 sites on 155 pages**. Paragraph starts at the top of a page, and starts
  preceded by labels or drawings, are excluded.
- Space proxy (text-level, study 146 used pixels): a character is **clear** if its
  position in the line (EVA characters, spaces counted) lies beyond the end of the
  previous line, otherwise **covered**.
- Family `{k, t, p, f}` - the four gallows signs of studies 146/147 - counted per line
  and bucket. ZL: 3160 family characters (2050 covered / 1110 clear); IT: 3277
  (2160 / 1117). Marginal shares ZL k/t/p/f = .400/.290/.251/.060, IT .401/.297/.242/.060.

## Method

Full definitions and decision rules: `PRE-REGISTRATION.md`. Summary:

- For a candidate ordered pair `(A,B)`, family shares are modelled as
  `theta_j * exp(beta * c * (1[j=A] - 1[j=B]))`: a substitution from `B` to `A` that
  keeps the family total fixed (the "precise loss" constraint). `theta` is estimated
  on training folds, `beta` by 1-D Newton (checked against scipy on three pairs:
  identical to 1e-8).
- Score of a pair: held-out log-likelihood gain over the null, 5 folds grouped by
  page (a page is never split). Choose the best pair if its gain reaches 4.6 nats,
  otherwise abstain.
- Known witnesses: simulations reusing the real lines' bucket totals, page family
  shares drawn from a Dirichlet, and an imposed substitution (odds ratio 9 between
  covered and clear, as in study 147; odds 2, 3, 5 in a descriptive grid).
- Pre-registered gates (study 147's): at least **800/1000** exact identifications
  (pair and direction) and at most **20/1000** wrong choices per directed scenario;
  at most 20/1000 wrong in the null and label-permuted controls.
- A mathematical note that matters below: with a binary covariate the score depends
  only on the per-fold 2x4 aggregate table (covered/clear x family member), because
  both the training and the held-out likelihood are functions of those aggregates.

## Results

Code: `src/q17lib.py`, `src/run_experiment.py`; numbers in `data/results_ZL.json`
and `data/results_IT.json`, tables in `data/summary.md`. Each corpus run takes
about 10 minutes.

### 1. Family composition under and after the ink above (descriptive)

Odds ratio (clear vs covered) of each member, with a page-level bootstrap interval
(2000 resamples of pages; `data/member_odds.json`):

| member | ZL OR [95%] | IT OR [95%] |
|---|---:|---:|
| `k` | 0.599 [0.490, 0.745] | 0.604 [0.498, 0.734] |
| `t` | 1.100 [0.880, 1.355] | 1.056 [0.853, 1.298] |
| `p` | 1.440 [1.178, 1.732] | 1.469 [1.225, 1.770] |
| `f` | 1.679 [1.218, 2.345] | 1.793 [1.329, 2.478] |

The `p+f` share of the family rises from 27.5% (covered) to 37.6% (clear) in ZL and
from 26.5% to 37.2% in IT. This reproduces the direction of study 146 on the whole
corpus in both transcriptions: one-legged gallows gain where the line above has
ended, `k` loses, `t` is flat.

### 2. Pair identification on the manuscript (pre-registered)

Held-out gain in nats; `+` means the first member gains, `-` that it loses.

| pair | ZL | IT |
|---|---:|---:|
| `k f` | **14.705** (-) | **14.670** (-) |
| `k p` | 13.057 (-) | 13.462 (-) |
| `k t` | 5.695 (-) | 5.000 (-) |
| `p f` | 1.436 (+) | 0.264 (+) |
| `t p` | 0.730 (-) | 1.219 (-) |
| `t f` | -0.501 (-) | 0.602 (-) |

Decision at margin 4.6: **`f` gains from `k`** in both corpora (dLL 14.705 ZL,
14.670 IT; the second-best pair is `p` from `k` at 13.1/13.5). Controls:

| control | ZL | IT |
|---|---|---|
| C2 permutation of the blank within page (999) | 0 at least as high, **p = 0.001** | 0 at least as high, **p = 0.001** |
| C1 placebo (line two above), same sites | 4.03, abstains (true space 14.65) | 0.39, abstains (true space 14.62) |
| C4 hand-3 pages only | n=263, `k f`, `f` gains, 13.342 | n=270, `k f`, `f` gains, 15.688 |
| C6 token-level clear instead of character-level | n=494, `k f`, 17.282 | n=524, `k f`, 16.652 |
| C5 margin sensitivity 2/3/5/8 | chooses at all | chooses at all |
| C3 cross-corpus agreement | same pair and gainer in ZL and IT | |

The permutation control keeps the signs fixed and only redistributes the actual
line ends within each page, so it also covers the possibility that gallows simply
prefer certain positions in the line. The placebo shows that the blank two lines
above does not carry the effect.

### 3. Known witnesses (simulations, 1000 per scenario)

All **12 directed substitution scenarios** (each member gains from each other,
odds 9) were identified **1000/1000** times, with 0 wrong and 0 abstentions, in
both ZL and IT: all 12 gates pass (>= 800 correct, <= 20 wrong). The null gives
1000/1000 abstentions in ZL and 998 abstentions + 2 wrong in IT (gate: <= 20 wrong,
passes). The family-wide gain control (all shares x4, composition unchanged) gives
1000/1000 abstentions in both. The descriptive grid at odds ratios **2, 3 and 5**
also identifies all 12 directed pairs 300/300 times in both corpora: at this
sample size the method is far more sensitive than the 9x effect used for the gate.

The **two-gainer** descriptive scenario (`p` gains from `k` and `f` gains from `t`)
is never identified as such - the single-pair model always names one pair
(ZL: `p>k` 990, `p>t` 10; IT: 992 / 8). This is a genuine limitation of the
single-pair assumption, and it matters for the manuscript, where both `p` and `f`
appear to gain.

### 4. The pre-registered label-permutation control fails - and is invalid

`S16` (family labels permuted within each bucket) chose a pair in **200/200**
replicates in both corpora, against the gate of at most 20/1000 wrong. This is a
failure of the *control*, not of the method: permuting labels within each bucket
preserves each bucket's member totals exactly, and section 1's mathematical note
says the score is a function of exactly those aggregates. The diagnostic
(`src/diag_s16.py`) confirms it: the permuted score is **identical** to the real one
(14.705, pair `k f`, beta -313.72, in every replicate). The control cannot fail to
choose; it was mis-specified in the pre-registration. A corrected null that
permutes the clear/covered assignment within each line (keeping each line's clear
count) gives max dLL 0.40-1.30 over three replicates, i.e. abstention. The
within-page permutation of the blank (C2) is the valid real-data null and rejects
at p = 0.001 in both corpora.

### 5. Post-hoc model comparison (descriptive, not pre-registered)

Held-out gain over the null for named models on the aggregate table
(`src/model_compare.py`, `data/model_compare.json`):

| model | ZL | IT |
|---|---:|---:|
| full (each member free, 3 df) | 16.025 | 16.461 |
| two: `p<-k` and `f<-k` | 16.387 | 15.676 |
| two: `p<-t` and `f<-k` | 15.630 | 16.211 |
| two: `p<-k` and `f<-t` | 12.737 | 14.375 |
| single `f<-k` | 14.705 | 14.670 |
| single `p<-k` | 13.057 | 13.462 |
| one-leg vs two-leg (`p,f` vs `k,t`) | 10.685 | 12.369 |

The full model gains only about 1.3-1.8 nats over the best single pair, and the
best pair changes between the two-gainer variants across corpora. The stable facts
are: `k` loses, `p` and `f` gain, `t` is flat; which gainer is paired with which
loser is not resolved.

## Answer to Q17

On known witnesses, yes: with the precise-loss constraint and cross-fitting, the
space identifies the right counterpart in 1000/1000 trials for every directed pair
in both transcriptions - the failure of study 147 (604/1000 at best) is repaired at
the text level, and the 800/1000 gate passes. On the manuscript, the space effect is
real (permutation p = 0.001 in ZL and IT, placebo negative) and points to `k` as the
replaced graphy with `p` and `f` as gainers; the single-pair label `f<-k` is the best
single summary but not a resolved counterpart, because the data contain two gainers
and the one-pair model is misspecified (section 3). The pre-registered overall
criterion (all 12 directed gates) is met; the pre-registered S16 gate is not, for
the design reason documented in section 4.

## Limitations

- The space is a text proxy (previous line width in EVA characters, uniform
  character width), not the pixel distance of study 146; `i` and `ch` do not have
  the same width, and internal blanks of the previous line are ignored.
- The known witnesses are generated from the same model family the method fits
  (one substitution, fixed family total), so their power is optimistic; the
  two-gainer scenario shows the misspecification cost.
- With a binary covariate the score uses only the 2x4 aggregate table per fold;
  line-level structure enters only through the folds.
- Conditioning on the per-bucket family totals ignores any part of a substitution
  that would also change how many gallows fall in the clear region.
- ZL and IT are two transcriptions of the same document, not independent witnesses.
- Page-level heterogeneity is handled by the page-grouped folds and the page
  bootstrap, not by a random-effects model.
- No meaning, no reading, no language claim: the gallows are transcription signs.

## Next test

1. Repeat study 146's pixel measurement of the blank above each character on a
   larger set of Yale scans and re-run this identification with the pixel
   covariate; the text proxy and the pixels can then be compared directly.
2. Pre-register a two-gainer model (`p` and `f` gaining against `k`) with a
   held-out criterion, since the single-pair model is misspecified on the
   manuscript.
3. Apply the same procedure to an external witness with documented abbreviation
   substitutions (a Latin manuscript where expansions are known) to obtain a
   truly independent known witness.

## Files

- `PRE-REGISTRATION.md` - plan and decision rules written before the target run.
- `REPORT.md` - this report.
- `src/ivtff.py` - IVTFF parser reused from wave8/h1-line-filling.
- `src/q17lib.py` - sites, buckets, pair model, simulation.
- `src/run_experiment.py` - full run per corpus (`python3 src/run_experiment.py ZL`).
- `src/summarize.py`, `src/describe.py`, `src/describe_members.py`,
  `src/model_compare.py`, `src/check_newton.py`, `src/diag_s16.py` - tables,
  bootstrap, post-hoc comparison, numerical checks.
- `data/results_ZL.json`, `data/results_IT.json`, `data/summary.md`,
  `data/member_odds.json`, `data/model_compare.json`, `data/describe.log`,
  `data/run_IT.log`, `data/codex-sources/` (PISTES.md and the 146/147 reports and
  tables fetched from `alxbouchard/voynich-research`).
