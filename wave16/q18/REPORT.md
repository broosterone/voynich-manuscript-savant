# Q18 - Space above a first line: does the `p f` choice follow the moving end of the previous paragraph?

Workstream Q18, wave 16, Voynich assault, 2026-12-16. Folder
`wave16/q18/`. Pre-registration: `PRE-REGISTRATION.md`, written before any
permutation score or p-value of this workstream was computed. No word is
assigned a meaning anywhere in this work.

## Résumé (français)

**Question.** Q18 (`alxbouchard/voynich-research`, `docs/PISTES.md` après
l'étude 145): ne pas réutiliser les mêmes formes pour régler le contrôle des
abréviations; l'espace au-dessus d'une première ligne varie avec la fin du
paragraphe précédent - une prédiction sur le geste du copiste.
**Source.** PISTES.md; RAPPORT de l'étude 145 (abréviations) et de l'étude 146
(blanc au-dessus), avec leurs protocoles.
**Données.** ZL3b-n.txt (EVA; principale) et IT2a-n.txt (EVA-T; réplication);
GC2a exclu (v101). Lignes P0 seulement.
**Méthode.** Aux débuts de paragraphe suivant une fin de paragraphe de la même
page, chaque `k t p f` isolé est classé « après » (au moins une unité EVA à
droite de la fin de la ligne précédente), « dessous » (au moins une unité à
gauche) ou neutre. Statistique = somme des produits centrés (zone x `p f`),
comparée à 19 999 permutations réassignant une fin entière par ligne dans
chaque page.
**Résultats.** ZL: S = 146,36, moyenne de permutation 96,32 (écart-type 8,32),
p = 0,00005 (0/19 999); IT: S = 137,97 contre 88,48, p = 0,00005. Six sextiles
positifs sur six. Les fins voisines donnent p = 0,92 et 0,99. L'OR stratifié par
ligne vaut 3,60 [2,48; 5,05]. La calibration simulée donne 0,2 % de fausses
alertes sans effet, 0,0 % avec l'effet inverse et 98,4 % de détections pour un
rapport de cotes de 4.
**Limites.** E est une largeur de texte, non une fin d'encre; ZL et IT sont un
seul manuscrit; le blanc vertical réel n'est pas mesurable depuis la
transcription; `t` suit aussi le même sens, donc l'effet n'est pas propre aux
formes à un montant.
**Prochain test.** Mesurer la géométrie d'encre sur les scans Yale hors cahier 20
et conditionner le test d'abréviation sur la zone d'espace.

## Question and source

Q18 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`alxbouchard/voynich-research`, `docs/PISTES.md` (after study 145):

> S145: do not reuse the same forms to tune the abbreviation control; the space
> above a first line varies with where the previous paragraph ends - another
> prediction on the scribe's gesture.

Source material (copied into `data/`):
- `research/2026-12-15-lettres-abregees/` - RAPPORT.md (study 145, the
  abbreviation test that stopped on its Latin control), PROTOCOLE.md,
  METHODS.md, `resultats/latin_summary.csv`, `resultats/latin_marks.csv`.
- `research/2026-12-15-blanc-au-dessus/` - RAPPORT.md (study 146, the space
  above a first line, measured on scans of quire 20), PROTOCOLE.md, METHODS.md,
  APRES.md.
- `docs/PISTES.md` (via the Q1 map).

Our relevant waves: `wave8/h1-line-filling` (packing mechanics do not explain
the line-level structure), `wave13/q19-abstention-f115r` (the Davis expansions
`f = te`, `p = ke` fail an out-of-neighbourhood trigram prediction),
`wave4/b7-paragraphs` (paragraph-initial words are gallows-initial).

## What the two clauses of Q18 ask

**C1 (method).** An abbreviation control must not tune and evaluate the same
forms. Study 145's protocol already states this rule: all query spellings seen
in the 16,000 tuning lines are removed, even if they reappear later. Its
historical control then failed for size, not for circularity: 13 unseen
spellings against the 30 required per mark, 6 correct decisions and 7
abstentions. No Voynich ranking was executed.

**C2 (empirical).** The blank above a first line depends on where the previous
paragraph's last line ends. If the scribe draws one-legged gallows to use that
blank, `p f` should be more frequent beyond the actual end, and should follow
it when it moves between paragraphs - not merely be frequent at paragraph
starts.

## Data and parsing

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL, EVA) and `IT2a-n.txt` (IT, EVA-T),
  parsed with the IVTFF parser of `wave8/h1-line-filling` (copied to
  `src/ivtff.py`).
- P0 lines only. A pair is a paragraph-start line L (`<%>`) immediately
  preceded on the same page by line n-1, a P0 line carrying `<$>`.
- Excluded: all of f115r (disputed hand boundary), L with fewer than three
  tokens.
- Sites: standalone `k t p f`, not the first token, clean token
  (`^[a-z]+$`), one gallows per token, not part of `ckh cth cph cfh`.
- ZL: 446 pairs, 435 lines with sites, 2,185 sites (542 `p f`). IT: 456 pairs,
  444 lines, 2,227 sites (546 `p f`).
- GC2a excluded: v101 alphabet, not EVA-comparable.

## Method (pre-registered)

Full definitions in `PRE-REGISTRATION.md`. E = width of the previous line in EVA
units (the text proxy of the upper ink end of study 146). d = x - E for a site at
character offset x. Primary margin m = 1 EVA unit: c = +1 if d >= 1, -1 if
d <= -1, 0 otherwise (kept in the sum). g = 1 for `p f`, 0 for `k t`.

S = sum over lines of sum over sites (c - mean_l(c))(g - mean_l(g)).

Permutation: on each page, reassign one entire endpoint per line (without
replacement). B = 19,999; one-sided p = (1 + #{S_perm >= S_obs}) / (1 + B).

Decision: SUPPORTED if S > 0, p <= 0.005, positive in at least 5 of 6
page-order sextiles and strictly positive after removing each sextile.

## Results

### Primary

| corpus | sites | S_obs | permutation mean (sd) | p | sextiles positive | leave-one-out |
|---|---:|---:|---:|---:|---:|---|
| ZL | 2,185 | **146.36** | 96.32 (8.32) | **0.00005** (0/19,999) | 6/6 | all positive |
| IT | 2,227 | **137.97** | 88.48 (8.13) | **0.00005** (0/19,999) | 6/6 | all positive |

The pre-registered decision is **SUPPORTED** for ZL, and the same verdict holds
for IT. The permutation mean is not zero because even a random endpoint keeps
the within-line position gradient of `p f`; the test asks whether the actual
endpoint aligns with the `p f` positions better than a random one. The score is
not carried by a few lines: the top 10 lines give 17% of the total, and removing
the top 5 leaves 132.7 (ZL) and 124.4 (IT); 167 of 435 lines (75% of the 224
lines with contrast) contribute positively.

### Controls

| control | ZL | IT |
|---|---|---|
| displacement, previous paragraph end | S = 84.3, p = 0.92 | S = 72.4, p = 0.97 |
| displacement, next paragraph end | S = 76.5, p = 0.99 | S = 77.9, p = 0.90 |
| margin 0 / 2 / 4 / continuous | all p = 0.0002 (0/4,999) | all p = 0.0002 |
| quire 20 subset (f103-f116) | S = 124.1, p = 0.0001, 6/6 | S = 120.0, p = 0.0001, 6/6 |
| first lines identical in ZL and IT | S = 60.4, p = 0.0001 (165 pairs, 805 sites) | - |

The displacement controls sit at the permutation mean: an endpoint taken from a
neighbouring paragraph carries no information. Every margin and the continuous
version agree. The quire-20 subset - the population of study 146 - gives the
same answer, and so does the subset of first lines whose tokens are identical in
both editions.

### Simulation calibration (pre-registered)

Five hundred new replicates per condition, 999 common permutations, per-line
counts of `p f` held at their observed values (only their placement varies; the
dead zone uses the geometric mean of the two sides).

| condition | positive decisions | rate | required | verdict |
|---|---:|---:|---:|---|
| no effect | 1/500 | 0.2% | <= 2% | pass |
| odds x4 after the end | 492/500 | **98.4%** | >= 80% | pass |
| odds /4 after the end | 0/500 | 0.0% | <= 2% | pass |

The test detects the pre-registered effect with high power and does not fire
without it or with the opposite effect.

### Effect size and form composition (post hoc, not pre-registered)

- Mantel-Haenszel odds ratio, strata = line, `p f` after vs under: **3.60**
  [2.48, 5.05] in ZL, **3.34** [2.29, 4.66] in IT (page bootstrap).
- Raw shares in ZL: `p f` is 17.3% of `k t p f` under the line above, 35.7%
  after the end; over all P0 lines it is 8.3%. The first line is therefore
  enriched even under the previous line (a paragraph-start convention or word
  choice), and the endpoint-following is an additional effect. If the after
  sites had the under rate, the first-line share would be about 17%, so the
  endpoint mechanism accounts for roughly half of the first-line excess over
  the global rate (indicative decomposition only).
- The shift is not specific to one-legged forms: `t` among `k t` rises from
  34.1% under to 48.8% after (MH OR 1.33 [1.04, 1.70]), while the `p f` effect is
  much larger. This is consistent with a general preference for narrower forms
  in the cleared zone, not with an exclusively one-legged ornament.
- Excluding the first 1, 2 or 3 tokens of the line leaves the effect at
  p = 0.0002 each time (S = 146.4, 124.6, 98.3 in ZL; 138.0, 117.8, 90.6 in IT).
- Within-page correlation between E and the first-line width is 0.08 (ZL) /
  0.10 (IT); adjusting E by the pooled within-page slope leaves S = 145.0 (ZL) /
  135.9 (IT), both p = 0.0002.

## What Q18 can and cannot close

**C2 is answered in the text layer.** The `p f` choice follows the actual,
moving end of the previous paragraph; the displacement controls show that it
does not merely follow "paragraph start" or a neighbouring line. This supports
the scribal-gesture prediction of study 146 using the transcriptions alone.

**C1 is a constraint, not an empirical question.** The C2 test consumes exactly
the forms an abbreviation test needs: all 542 `p f` sites of ZL are occurrences
of the same two forms that `wave13/q19` evaluated (353 `f` and 1,368 `p`
occurrences). Since EVA has no other one-legged gallows, there is no disjoint
form class for the space test. A future abbreviation test on `p f` must either
condition on the space zone or use a prediction that does not depend on
`p f` placement. Study 145's Latin control already implemented form
disjointness; what it lacked was 30 unseen spellings per mark.

**What is missing.** Vertical clearance - the height of the blank above the
line - cannot be measured from a transcription. The image study 146 measured it
on quire 20 and found it; reproducing that on other quires, and deciding whether
the forms drawn in the blank are ornament or abbreviation, requires the Yale
IIIF scans and letter rectangles. No further progress on that part is possible
from text alone.

## Limitations

- E is an EVA text width, not an ink end: multi-character glyphs (`ch`, `sh`)
  count as two units, and inter-word spaces as one. The proxy is noisy; noise
  attenuates, it does not create, the association.
- ZL and IT are two editions of one manuscript, not independent witnesses.
- The permutation assumes paragraph-final line lengths are exchangeable within
  a page under the null. Pages with a single pair have no permutation freedom
  and contribute a constant.
- The first-line enrichment that is *not* explained by the endpoint (17.3%
  under vs 8.3% overall) remains a separate convention or word-choice effect.
- `p f` are not the only shifted forms (`t` vs `k` moves too), so the result
  supports "the scribe adapts form choice to the space" rather than a specific
  one-legged ornament.
- The calibration keeps the observed per-line counts; it measures the power of
  this test on this layout, not a property of the manuscript.

## Next test

Use the Yale IIIF scans to measure, on quires outside 20, the horizontal
distance from each `k t p f` site to the upper ink end and the vertical
clearance; predict the `p f` class from the measured geometry before opening
the letters. Separately, redo an abbreviation test on `p f` conditioned on the
space zone, or on a form set disjoint from the space test.

## Files

- `PRE-REGISTRATION.md` - population, statistic, permutations, thresholds,
  controls, decision rules (written before the test).
- `src/ivtff.py` - IVTFF parser (from wave 8).
- `src/q18lib.py` - corpus loading, site extraction, statistic, permutations.
- `src/run_q18.py` - `primary` and `calibrate` runs (`data/primary.json`,
  `data/calibration.json`).
- `src/test_q18.py` - unit checks of the statistic on toy data.
- `src/posthoc_sensitivity.py`, `src/posthoc_token_position.py`,
  `src/posthoc_concentration.py`, `src/check_confound2.py` - post-hoc checks
  (`data/posthoc.json`).
- `src/explore_*.py` - descriptive design inputs.
- `data/` - results and fetched Codex source files.
