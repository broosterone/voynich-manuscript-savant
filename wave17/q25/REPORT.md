# Q25 - f41v pending; a vocabulary associated with figures

Workstream Q25, wave 17, Voynich assault, 2026-12-17. Folder
`wave17/q25/`. Pre-registration: `PRE-REGISTRATION.md`, written before any
new statistic of this workstream was computed (amendment A1, recorded
there, concerns only the synthetic marker of the power analysis). No word is
assigned a meaning anywhere in this work.

## Résumé (français)

**Question.** Q25 (S138, `docs/PISTES.md`) : garder f41v en suspens ; un
vocabulaire associé aux figures reste possible, même pour des figures
imaginées.
**f41v.** Audit des lectures publiées : f41v est la seule face à feuilles
subdivisées de l'ensemble primaire de l'étude 138 et son sommet est resté
incertain. Même coté, la classe D resterait à 1 face, alors que 5 sont
exigées ; il n'y a que deux dessins D sur 120 vues. L'élément manquant est un
plus grand nombre de faces à feuilles finement divisées, pas la cotation de
f41v.
**Vocabulaire.** Test étendu à toutes les étiquettes des six catégories de
figures (719 en ZL, 716 en IT) avec trois statistiques pré-enregistrées
(prédiction par mot entier, information mutuelle, partage d'affixes) :
aucune n'atteint le seuil dans l'une ou l'autre transcription (p ≥ 0,1099
partout ; seuil 0,0167). Les contrôles positifs fonctionnent et l'analyse de
puissance borne ce qui serait détectable : un mot partagé par 10 % des
étiquettes d'une catégorie n'est vu par le test des affixes qu'à 41 %, par
20 % toujours ; en dessous, rien. Les étiquettes sont à 90 % des hapax et
les catégories Ls et Lz ne partagent aucune page avec une autre, donc la
question n'est pas identifiable en l'état. Aucun mot n'est interprété.

## Question and source

Q25 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`alxbouchard/voynich-research`, `docs/PISTES.md` (after study 138):

> S138: keep f41v pending; a vocabulary associated with figures remains
> possible even for imagined figures.

The map records our status as partial (`wave3/b3-labels`,
`wave4/b4-label-registers`: label registers tested statistically, no
figure-word vocabulary established). The question has two clauses: the f41v
case and the figure-associated vocabulary.

Source material (read-only copies in `data/`, digests in
`data/inputs.sha256`):

- `research/2026-12-15-feuilles-et-ombelles/` - study 138 RAPPORT,
  PROTOCOLE, METHODS, `resultats/yale_lectures.csv`, `yale_strates.csv`,
  `yale_contrastes.csv`.
- `research/2026-12-15-concept-et-rangee/RAPPORT.md` - study 137, the label
  test the study-138 report points to for the vocabulary question.
- `research/2026-11-18-legendes-repetitions/` - RAPPORT, categories RAPPORT
  and `resultats.json` (the 445-label test).
- `research/2026-11-17-plantes-repetees/RAPPORT.md` - repeated drawings
  against their labels.
- `docs/PISTES.md` (via the Q1 map).

Our relevant waves: `wave3/b3-labels` (label catalog, repetition test) and
`wave4/b4-label-registers` (register overlap and repetition).

## What the sources already establish

### Study 138 (leaves and umbels, images)

Two AI readers per region rated the middle band (leaves `D` subdivided vs
`S` simple) and the top (`U` umbel fan vs `N` other termination) of botanical
views, votes recorded before the key was opened. The Dioscorides control
succeeded: Vienna 144r, 64 readable pairs, U in 10/17 faces with secondary
divisions vs 10/47 without, +37.5 points, one-sided p = 0.0061; on a second
copy, 58 pairs, 7/14 vs 10/44, +27.3 points, p = 0.0559 against the looser
0.10 threshold fixed for that comparison.

On the 120 Yale botanical views: leaves - **two** drawings received two
votes for subdivided leaves (f41v and f36r), 98 two votes for the simpler
class, 20 no verdict; tops - 11 fans, 65 other terminations, 44 abstentions.
On the 62 primary faces (one per folio, `yale_strates.csv`): 30 have both
regions rated, **all in the same leaf class**, so no comparison at constant
hand and variety is possible; there is a single informative subdivided-leaf
case against five required. f41v has lobed leaves and a large blue fan-like
top; the two top readers answered "uncertain", so its tip stays unscored.

### Study 137 (same drawing, same row)

The published row dictionary recovers 98.23% of its own addresses in one
draw (7.542 bits of address uncertainty fall to 0.062 after seeing the
output), but on the manuscript 19 plant-label pairs gave only two producible
rows, none reappearing in the readable words of the proposed notice; the
threshold of five successes was out of reach whatever the page attribution.
The report concludes that a very precise reading of the recorded labels is
closed in one draw, while compound names, graphic variants or different
uses of prose labels remain possible.

### The 445-label category test (2026-11-18)

445 single-word labels on 19 folios, six figure categories: 9 correct
predictions, 61 wrong, 375 abstentions (354 words absent from other folios,
21 ties). The pre-registered null (categories shuffled among inscriptions
of the same folio) gives on average 14.22 correct; 959 of 999 permutations
reach at least the observed 9. All 48 star labels are different words; all
18 container labels are different. Artificial controls: a constant word per
object type recovers all 445, a page-specific word abstains at all 445.

### Repeated drawings (2026-11-17)

Nine catalogued drawing pairs; one strict pair. Its label `tolsasy` is
absent from the prose of all 126 botanical pages compared; among eight
readable labels none reappears as a whole word on the indicated page, in
either transcription.

### Our waves

- B3 (`wave3/b3-labels`): repeated labels are **not** more common than
  token-frequency chance - ZL R = 55 vs null mean 58.88 (p = 0.9993),
  E = 96 vs 123.88 (p = 1.0); IT R = 54 vs 58.91, E = 97 vs 129.99. The
  machinery is calibrated (planted reuse detected, no false positives on
  i.i.d. corpora).
- B4 (`wave4/b4-label-registers`): cross-register overlap O_within = 4 vs
  13.62 (p = 0.0001) in ZL and 7 vs 12.51 (p = 0.0092) in IT; within-cell
  repetition W = 111 vs 81.67 (p = 0.0001) and 147 vs 122.19 (p = 0.0015).
  Both effects **vanish** when single-character labels are removed, when
  key-like pages are removed, and under a stricter page-level null; they
  are carried by single-character labels and by page clustering, not by a
  vocabulary difference between figure registers.
- Repo context: the label-object study found no link at its fixed
  threshold between label form and neighbouring object, the zodiac-ring
  study none between label form and ring; the absence of final `r` on
  container labels resists controls but cannot be confirmed for lack of
  other labelled containers.

## Part 1 - f41v (audit)

Exact votes (published `yale_lectures.csv`): f41v = leaf `D`, tip `-`
(both top readers uncertain). Primary set (`yale_strates.csv`, 62 faces):

| class | both-scored | required |
|---|---:|---:|
| leaf D | 0 | >= 5 |
| leaf S | 30 | >= 5 |
| tip U | 6 | >= 5 |
| tip N | 24 | >= 5 |
| total pairs | 30 | >= 24 |

Among all 118 transfer views only **two** drawings are leaf-D (f36r D-N,
f41v D-). Scoring f41v's top would give at most D = 1 (or 2 with f36r); the
pre-registered >= 5 per leaf class is unreachable, the contrast distribution
stays empty and no p-value can be computed. Decision rule (fixed in the
pre-registration): f41v cannot change the study-138 decision. Keeping it
pending is correct, but it is not the bottleneck: the missing item is more
subdivided-leaf faces with readable tops (at least three more even if every
existing D drawing were scored). Scoring f41v itself would need a fresh,
blinded, separately pre-registered rating; the old votes must not be reused.

## Part 2 - figure-associated vocabulary (new analysis)

### Data

All IVTFF label loci with qualifier Lf Ln Ls Lz Lt Lc, B4 parser, ZL primary
and IT replication: **ZL 719 labels / 803 tokens / 622 distinct texts** (563
hapax labels; most frequent `otaly` x8), **IT 716 / 823 / 628** (577 hapax;
`otaly` x6). 42 pages, 20 folios, 19 pages carrying more than one category.
Only the pairs Lc-Lf (12 pages) and Ln-Lt (7 pages) ever co-occur on a page;
Ls (4 pages) and Lz (12 pages) never share a page with another category,
so a within-page test cannot touch them at all.

### Control C0

My implementation reproduces the published 445-label test exactly: the same
per-location predictions and outcomes (0 of 445 mismatches), 9 correct, 61
wrong, 21 ties, 354 absent; my 999-permutation null (seed 68075) gives mean
14.317 (published 14.22) and 977/999 >= 9 (published 959/999).

### Primary results (9,999 permutations, seed 20261217, within-page null)

| transcription | statistic | observed | p |
|---|---|---:|---:|
| ZL | A whole-label correct | 382 | 0.9441 |
| ZL | B token MI (bits) | 1.871 | 0.7115 |
| ZL | C cross-page affix pairs | 17,265 | 0.1468 |
| IT | A whole-label correct | 385 | 0.9161 |
| IT | B token MI (bits) | 1.848 | 0.3647 |
| IT | C cross-page affix pairs | 16,328 | 0.2854 |

The pre-registered claim threshold is p < 0.0167 in both transcriptions
(0.05/3 per transcription). Nothing is close; every one-sided p-value is
above 0.14 in the primary runs.

### Sensitivities (p-values)

| variant | ZL A / B / C | IT A / B / C |
|---|---|---|
| S1 single-word labels | .9524 / .6095 / .1454 | .9927 / .7657 / .4851 |
| S2 tokens without '?' | .9413 / .7548 / .1099 | .9200 / .5287 / .3654 |
| S4 within-folio null | .9302 / .7115 / .1468 | .9347 / .3647 / .2854 |
| S5 B on multi-page tokens | - / .8959 / - | - / .6292 / - |

The smallest p-value of all manuscript tests is 0.1099 (ZL, S2, C), far
from 0.0167. The A statistic was re-run with its final implementation after
a semantics fix (one voice per folio and category, as pre-registered); only
the final values are reported.

### Power analysis

Marker `qqq` appended to a fraction q of the Lf labels (which share pages
with Lc), 100 replicates per q (200 at q = 0), 499 permutations, seed
20261218. Detection rate at p < 0.05:

| q | 0 | 0.02 | 0.05 | 0.10 | 0.20 | 0.50 | 1.00 |
|---|---:|---:|---:|---:|---:|---:|---:|
| B | 0 | 0 | 0 | 0 | 0 | 1.00 | 1.00 |
| C | 0 | 0 | 0 | 0.41 | 1.00 | 1.00 | 1.00 |

A at q = 1: observed 527, p = 0.002 (the 499-permutation floor), so A
detects a saturated plant too. Calibration at q = 0: 0/200 false positives
for B and C (the tests are conservative).

### Reading

1. **No figure-associated vocabulary is detected** at any level: whole
   label, token, or shared affix, in either transcription, in any
   pre-declared sensitivity.
2. The positive controls and the C0 reproduction show that the machinery
   is not blind: it recovers the published test exactly, detects saturated
   plants, and detects a shared suffix in 20% of a category's labels with
   full power.
3. The negative is bounded, not absolute. A shared word or suffix in 5% or
   fewer of a category's labels would be missed; at 10% the affix test
   catches it 41% of the time and the token test never. So the data exclude
   a *large* shared vocabulary, not a small one.
4. The decisive structural limit is elsewhere: Ls and Lz never share a page
   with another category, so their vocabulary is inseparable from page and
   hand style; and with 90% hapax types there is almost nothing repeated to
   associate with any figure type.

## Verdict on Q25

**f41v clause: closed as non-blocking.** The audit shows that keeping f41v
pending is correct but that no rating of f41v can bring study 138 to its
pre-registered minima: the missing item is at least three more subdivided-
leaf faces with readable tops, not f41v's top. A fresh blinded rating is the
only way to score f41v itself and must be pre-registered separately.

**Vocabulary clause: not identifiable with the current label data; Q25
stays open.** The strongest tests on the full label inventory show no
association, and the power analysis bounds what could have been seen. What
is missing, precisely: (i) repeated label forms attached to repeated
instances of the same figure type - the 719 labels are 622 distinct texts,
48 star labels are 48 words, 18 container labels are all different; (ii)
pages where star or zodiac labels co-occur with another figure category, to
separate vocabulary from page style; (iii) a figure taxonomy finer than the
layout qualifiers (two different plants are both Lf); (iv) an external
semantic anchor - a gloss or a name of known value - even for one label;
(v) more secure label-to-figure attachments. A vocabulary associated with
imagined figures remains possible; nothing here refutes it.

## Limitations

- The qualifier categories are layout categories (plant fragment, star,
  zodiac figure, nymph, other bath detail, container), not a taxonomy of
  depicted objects.
- Category is almost confounded with page and hand: Ls and Lz occur on
  pages that carry no other category.
- The labels are 90% hapax types; no test can estimate a vocabulary that is
  not repeated anywhere.
- ZL and IT are one manuscript, not independent samples.
- The power analysis plants a whole-token marker; a vocabulary expressed by
  variable spellings or non-formal associations would have different
  power.
- No semantic claim is made: a shared form is not a shared meaning.

## Files

- `PRE-REGISTRATION.md` - design, thresholds, decision rules, amendment A1.
- `REPORT.md` - this report.
- `src/ivtff_ext.py` - B4 parser (read-only copy).
- `src/extract_labels.py` - label extraction and cross-check of the 445
  published locations.
- `src/repo_control.py` - C0 reproduction.
- `src/analysis.py` - statistics A/B/C and permutation engine.
- `src/run_block.py`, `src/compile.py` - checkpointed runs and summary.
- `data/` - source documents, `inputs.sha256`, `f41v_audit.json`,
  `blocks/*.json` (one per pre-registered block).
