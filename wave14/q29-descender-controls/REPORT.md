# Q29 - Descender controls: independent manual landmarks and orientation

**Résumé (français).** La question Q29 vient de l'étude 134 du dépôt Codex (retour de plume et jambages). Elle demande des repères manuels indépendants qui tiennent compte de l'orientation de chaque étiquette, et rappelle qu'inverser le signe de la prédiction après avoir vu le résultat n'est pas une validation. Nous n'avons pas pu inspecter les images dans cette exécution : le test de calibrage visuel a échoué, donc l'annotation manuelle pré-enregistrée n'a pas été réalisée ; 18 extraits IIIF et les planches quadrillées correspondantes sont prêts. La partie textuelle et numérique est complète : les seuils publiés de l'étude 134 sont reproduits exactement ; l'audit d'orientation (50/51 bords droits identiques, f72r1.9.w1 décalé de 102 px) ne change aucun verdict ; la couverture reste 66 % (33/50) au mieux, sous le seuil de 75 %. Un test pré-enregistré nouveau montre que les étendues de masque humain diffèrent entre `aiin` et `ain` (médianes 10 contre -1 ; p = 0,0028 par permutation), résultat suggestif mais confondu avec page et main. Prochain test : la passe visuelle à deux annotateurs indépendants sur les extraits déjà préparés.

## Question

Q29, from the open-questions map: "S134: descender controls would need independent manual landmarks that account for each label's orientation; flipping the prediction sign after observation is not validation."

Two demands are packed into it: (a) a descender control must compare the automatic measure against landmarks marked manually, independently of the volunteer masks it is meant to control, and each label's orientation must be established before comparing; (b) a directional claim chosen after seeing the data is a new hypothesis, not a validation of the old one.

## Source

Study 134, "Le retour de plume porte-t-il une distinction oubliée ?" in alxbouchard/voynich-research, directory `research/2026-12-15-retour-de-plume/`. Files fetched on 2026-12-16 (RAPPORT.md, PROTOCOLE.md, ENCRE.md, METHODS.md, RESULTATS.csv, the four scripts and the ten result files). Every result file was re-downloaded and checked against the SHA-256 registry in RESULTATS.csv: 10/10 match. The source's question came from a 2019 note (Voynich Portal, "Maximizing the Minims") and an X discussion of f38v: can a long pen return on the final `n` of `Xain` stand for an extra minim, i.e. behave like `Xaiin`?

## Data

- 51 labels ending in `ain`/`aiin` from Ryan Allen's glyph map (CC BY 4.0), with volunteer-traced masks, the registered whole-group ink box, the EVA string, the Yale IIIF oid and the reference span ("truth", the same span() formula applied to the last human mask).
- The program's per-threshold votes and median estimate (`photographs.csv`), the right-edge alignment audit, the 160 long/short context pairs, the 500-digit synthetic control and the three known-language controls.
- Prepared but unused image material: 18 full-resolution IIIF region crops and gridded 4x sheets in `data/crops/` and `data/sheets/` (sample frozen in `data/sample.csv`).

## Method

`PRE-REGISTRATION.md` was written before any crop was viewed; AMENDMENT 1 (image inspection impossible; Study D added) was recorded before Study D was computed. Studies:

- **A (textual).** Re-derive the published ink evaluation from `photographs.csv` with the source's own `evaluate()` rules; recompute every orientation variant; recompute the context test; audit the sign-flip temptation on both tests.
- **B (image, pre-registered, not executed).** 18 labels (every third label in sorted order plus f72r1.9.w1), orientation side of the final `n`, two landmark pairs (foot vs top-left of the return), success criteria: coverage >= 80 %, |Span - truth| <= 8 px on >= 80 %, Spearman >= 0.70, |Span1 - Span2| <= 5 px on >= 80 %.
- **C (conditional).** Orientation-aware re-run of the exact measure by mirroring the frame about the group centre for left-oriented labels (span_original = -span_mirrored).
- **D (textual, pre-registered in AMENDMENT 1).** Mann-Whitney two-sided `aiin` vs `ain` on the 51 truth spans, Spearman of truth with EVA length, page-stratified exact sign test.

## Results

### 1. The published ink gate is reproduced exactly, and fails on coverage

Recomputing from `photographs.csv`: 34/51 returned, 29 within 8 px, coverage 0.6667, conditional accuracy 0.8529, Spearman 0.7430, MAE 6.671 - identical to the published `ink.json` in every field. The gate requires coverage >= 75 % (i.e. >= 38.25 answers), accuracy >= 80 % and rho >= 0.70: accuracy and rho pass, coverage fails (34 < 38.25).

Orientation variants (none pre-empts the verdict):

| variant | total | returned | coverage | accuracy | rho | passes |
|---|---:|---:|---:|---:|---:|---|
| all labels (published) | 51 | 34 | 66.7 % | 85.3 % | 0.743 | no |
| drop f72r1.9.w1 | 50 | 33 | 66.0 % | 84.8 % | 0.745 | no |
| f72r1.9.w1 estimate invalidated | 51 | 33 | 64.7 % | 84.8 % | 0.745 | no |
| post-hoc "without mismatch" | 50 | 33 | 66.0 % | 84.8 % | 0.745 | no |

The conditional accuracy also hides a selection effect: the program abstains exactly when its votes disagree. Of the 17 abstentions, 10 had fewer than two votes and 7 had a spread > 12 px. Accuracy over all 51 labels is 29/51 = 56.9 %, not 85 %. The returned errors are biased: mean signed error -4.21 px, median -2.0, negative for 27 of 34 labels - the program systematically finds a shorter return than the masks.

### 2. Orientation: one label is flipped, and it does not decide anything

`alignment.csv` compares the group's right edge with the final annotated glyph's right edge: 50 of 51 differences are exactly 0 px, one is 102 px (f72r1.9.w1). Exact equality on 50/51 is also direct evidence that the box given to the program is derived from the reference masks: localization is not independent, only the segmentation inside the window is. The one flipped label is the rotated foldout label; the source report's own reading is that its last sign is at the left, which is exactly the case Q29 anticipates. But since the gate fails on coverage by 4-5 answers in every variant, correcting orientation cannot revive it.

### 3. Sign-flipping after observation is not validation

Context test: 160 pairs in 28 bifolios, 59 right, 5 ties, 96 wrong, score 123/320 = 38.4 % (pre-registered threshold 60 %), whole-neighbour 46.9 % (threshold 55 %), one-sided permutation p in the predicted direction 0.9865 (pairs) and 0.9799 (blocks). The post-hoc reverse direction would look "significant" (approximately 0.0135 and 0.0201; illustrative two-sided 0.027 and 0.040) - but the direction was chosen after seeing the sign, on pairs already used, clustered in 28 bifolios. It is a new hypothesis requiring fresh data, exactly the move Q29 rules out.

Ink test: the measure is signed and has no constant expected sign - 14 of 51 truth spans are negative (range -19 to 65). Choosing each label's sign after seeing its truth would raise the within-8-px count only from 29/34 to 30/34 (mean absolute error 6.67 -> 5.92). The temptation exists but even fully exploited buys almost nothing.

### 4. Study D: the human masks do distinguish aiin from ain

36 `aiin` labels: median span 10.0 (mean 13.86). 15 `ain` labels: median -1.0 (mean 0.007). Mann-Whitney U = 444.5, rank-biserial 0.646, asymptotic two-sided p = 3.2e-4, Monte-Carlo permutation p = 0.0028 (200,000 draws, seed 20261216). On the 34 returned labels only: medians 9.0 vs 1.325, p = 0.0077. Confounds are real: only 4 pages contain both forms and there all 4 have aiin > ain (exact sign p = 0.125); truth correlates weakly with EVA length (Spearman 0.281, p = 0.046); and a long return physically continues over the preceding minims, so the "final n" mask may absorb them. The result is suggestive that the return length carries minim-count information, not conclusive.

### 5. Controls inherited from the source

Synthetic ink control: 500/500 within 8 px, rho 0.9998. Known-language context controls: French 82.5 %, Spanish 90.0 %, Italian 92.2 %; injected-signal corpus passes 100/100, null corpus passes 5/100 - exactly at the pre-registered limit of 5.

### Image data needed (for the future visual pass)

- Full-resolution JPEGs of the 18 (then 51) Yale IIIF images, oids in `data/sample.csv`; the region endpoint `/iiif/2/<oid>/<x,y,w,h>/full/0/default.jpg` was validated here and returns exactly the requested region.
- Crops must include at least 117 px left and 94 px above the group box for Study C to be re-runnable, because the source's search window extends that far (`a = max(x0-5, x1-117)`, `b = max(y0-8, y1-94)`); the prepared crops use 130/105 px margins.
- The volunteer mask archive (`register.json.gz`, `traced.json.gz`, Allen glyph map) to score truth, kept sealed from the annotators.
- Two independent annotators (or more), an annotation tool with the 10-px grid, and a recorded orientation decision per label before any landmark is compared.

## Limitations

- **No image inspection in this run.** The view_image tool delivered images only as base64 data, and a calibration image (random three-digit number, key not read) could not be read back. No manual landmark was therefore produced; Study B's criteria are untested and Study C was not run. The IIIF fetch and gridding pipeline is ready and validated only by file sizes and coordinates.
- I had read the published results before writing the pre-registration; blindness during any future annotation could only mean not consulting truth while annotating.
- A single annotator (me) is not an independent human expert; Q29's demand for genuinely independent landmarks would need at least two annotators who never see the masks.
- The `aiin`/`ain` comparison is post-hoc in its interpretation even though it was registered before computation; page, hand and prefix are confounded with the minim count.
- The 51 labels were not sampled at random; the source selected every available human trace ending in `ain`/`aiin`.

## Next test

A visual pass with the materials already prepared: two annotators independently mark, on the 18 gridded crops (extended to all 51), the orientation side of the final `n` and the two landmarks (foot, top-left of the return), blind to masks and to each other. Then apply the pre-registered criteria (coverage >= 80 %, agreement <= 8 px >= 80 %, Spearman >= 0.70, robustness <= 5 px). If they pass, re-run the exact measure with mirrored frames for left-oriented labels and test whether orientation-aware anchoring recovers the truth. Separately, replicate Study D on held-out pages to see whether the aiin/ain span difference survives page and hand.

## Files

- `PRE-REGISTRATION.md` (frozen rules + AMENDMENT 1)
- `src/analyze.py`, `src/make_sheets.py`
- `data/sample.csv`, `data/codex-134/` (verified sources), `data/derived/analysis.json`, `analysis2.json`
- `data/crops/` (18 IIIF crops), `data/sheets/` (18 gridded sheets), `data/vision-calibration.png` (calibration control)
