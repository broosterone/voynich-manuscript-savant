# Q59 - Green share and drawing size against words

Workstream Q59, folder `wave20/q59/`. Date 2026-12-17. Computational analysis only (PIL, numpy, scipy), no vision model. No word has a verified meaning.

## Résumé (français)

Même méthode que l'étude *mots et couleurs* du dépôt Codex (119 pages d'herbier, mots ZL vérifiés en IT, 2 000 permutations par cahier/langue et par bifeuillet), appliquée à deux autres traits mesurés par pixels : la part de vert et la taille du dessin (aire peinte en grandes taches). Aucun mot, début ou fin de mot n'est lié à l'un ou l'autre trait au-delà du hasard, et le classifieur global ne fait pas mieux que la fréquence du trait. La réplication exacte des résultats bleu/rouge d'origine valide la chaîne de calcul. Q59 est donc fermée pour ces deux traits, avec une bonne puissance pour un mot marqueur modéré.

## Question

Q59 (open-questions map): *Words and drawings: measure other pixel traits (green share, drawing size) with the same method that found no word-colour link.* The Codex study `research/2026-12-09-mots-et-couleurs` found no word, word start or word end attached to the blue or red paint of a herbal page's plant. This workstream applies its method to two further pixel traits of the drawing: **green share** and **drawing size**. Earlier waves d2-ink and d6-fullres measured ink and colour proxies against page-level anomalies (retouching, pigment, two ink layers); they never linked a pixel trait to words, which is what Q59 asks.

## Data

- **Pages**: 119 herbal pages (`$I=H`) with their own Yale IIIF image and paragraph text - the same sample and exclusions as the Codex study (fold-outs f90, f94v, f95 and f65r excluded).
- **Text**: ZL3b-n.txt (EVA), prose loci only, read with the Codex reader (`commun.py`); IT2a-n.txt for verification. Both are the shared read-only transcriptions of `tmp/voynich-2026-12-16/`.
- **Images**: Yale IIIF derivatives at 900 px width (`/full/900,/0/default.jpg`), cropped 8-92 % x 5-95 % as in `couleurs.py`. 119 files downloaded from the Beinecke IIIF service (image index of the Codex project).
- The blue/red/green detector reproduces the Codex `COULEURS.json` exactly on all 119 pages (max abs difference 0.0), confirming the same image source and crop.

## Traits and thresholds (pre-registered)

| trait | definition | threshold | pages with trait |
|---|---|---|---|
| GREEN | green pixel share (H 70-175 deg, S > 0.25, V > 0.35) | >= median 0.026833128 (2.68 %) | 60 / 119 |
| DRAWING | share of page pixels in painted components >= 2000 px (paint: S > 0.30, V > 0.40) | >= median 0.063000756 (6.3 %) | 60 / 119 |

Distributions over the 119 pages: green p25 1.15 %, median 2.68 %, p75 5.41 %, range 0-18.7 %; drawing p25 4.06 %, median 6.30 %, p75 8.51 %, range 0-22.6 %. The two traits are moderately correlated (Spearman 0.26). Binary median splits give balanced groups and maximal power. Secondary descriptive variants (not used in any decision): all-paint share (no component filter) p25 6.25 %, median 8.71 %, p75 11.42 %; robust paint bounding-box share p25 76.6 %, median 84.0 %, p75 91.1 % (the bounding box covers most of the page - text ink is chromatic too - so it is not a clean drawing-extent measure and was not tested). Full details in `PRE-REGISTRATION.md`.

## Method

Exactly the three test families of the Codex study (code copied, only the data paths changed; see `src/q59_tests.py`):

1. **Global classifier**: naive Bayes on word presence (words on >= 5 fitting pages), bifolios left out together; statistic = mean gain in bits per page over the trait frequency; 2000 permutations within (a) quire x Currier language and (b) bifolio.
2. **Word by word**: one-sided Fisher/hypergeometric test for every word on >= 5 pages; statistic = smallest p; 2000 permutations in the same two strata.
3. **Starts and ends**: EVA starts and ends of 1-3 signs on >= 10 pages; statistic = max |z| of the word-share difference; 2000 permutations in the same two strata.

**Decision rule** (as in the Codex study): a link is kept only if p < 0.025 in both permutation families in ZL and IT gives the same sign of gain / the same top word or unit. Otherwise: **no link found**, with power reported.

## Controls

### Replication of the original study (same scripts, same seeds)

The Codex scripts, unchanged except for the transcription path, reproduce the published numbers exactly:

| test | Codex published | re-run here |
|---|---|---|
| word, blue ZL | `dy` 76/41, p 0.57 / 0.64 | `dy` 76/41, p 0.5682 / 0.6432 |
| word, red ZL | `kchy` 26/15, p 0.55 / 0.58 | `kchy` 26/15, p 0.5532 / 0.5847 |
| word, blue IT | `olaiin` 9/8, p 0.66 / 0.72 | `olaiin` 9/8, p 0.6572 / 0.7151 |
| word, red IT | `shocthy` 7/6, p 0.62 / 0.66 | `shocthy` 7/6, p 0.6232 / 0.6647 |
| affix, blue ZL | start `of` 0.33 % / 0.06 %, p 0.52 / 0.74 | start `of` 0.33 % / 0.06 %, p 0.5182 / 0.7436 |
| affix, red ZL | start `tod` 0.05 % / 0.24 %, p 0.80 / 0.81 | start `tod` 0.05 % / 0.24 %, p 0.7951 / 0.8056 |
| affix, blue IT | start `c` 22.2 % / 27.1 %, p 0.87 / 0.97 | start `c` 22.2 % / 27.1 %, p 0.8681 / 0.9685 |
| affix, red IT | end `oar` 0.03 % / 0.22 %, p 0.43 / 0.40 | end `oar` 0.03 % / 0.22 %, p 0.4293 / 0.4018 |
| global, blue ZL | gain -1.49, p 0.24 / 0.41 | gain -1.4856, p 0.2419 / 0.4053 |
| global, red ZL | gain -1.19, p 0.18 / 0.45 | gain -1.1931, p 0.1764 / 0.4518 |

The word-level blue power (0.96 / 0.46 / 0.44 at 60/10, 40/10, 30/5 %) also matches the published 96 / 46 / 44 %. The global blue power at 60/10 (0.25) also matches the published 25 %. All three test families therefore reproduce the original study's numbers exactly: the pipeline is the same, end to end.

### Calibration

Ten random binary traits (prevalence 60/119) through the word-level test: p(quire x language) = 0.156, 0.891, 0.606, 0.967, 0.632, 0.957, 0.810, 0.192, 0.564, 0.876; p(bifolio) = 0.178, 0.942, 0.615, 0.977, 0.647, 0.950, 0.805, 0.283, 0.664, 0.918. No false positive; all ten are above 0.1, which is consistent with a uniform null but on the conservative side.

## Results

### 1. Word by word

| trait | transcr. | top word | pages of word | with trait | p quire x lang. | p bifolio |
|---|---|---|---:|---:|---:|---:|
| GREEN | ZL | `qokar` | 15 | 12 | 0.843 | 0.885 |
| GREEN | IT | `aiin` | 45 | 29 | 0.829 | 0.914 |
| DRAWING | ZL | `cheol` | 26 | 20 | 0.193 | 0.145 |
| DRAWING | IT | `ykar` | 13 | 12 | 0.165 | 0.120 |

No word is linked to either trait. The smallest raw word p is 0.002 (`cheol`, drawing, ZL), but the max-statistic null reaches it in 14-19 % of permutations, and the top word changes between ZL and IT.

### 2. Starts and ends of words

| trait | transcr. | top unit | share with / without | z | p quire x lang. | p bifolio |
|---|---|---|---|---:|---:|---:|
| GREEN | ZL | start `aii` | 1.45 % / 0.48 % | 3.67 | 0.060 | 0.078 |
| GREEN | IT | end `ody` | 2.70 % / 4.51 % | -2.83 | 0.753 | 0.851 |
| DRAWING | ZL | start `aii` | 1.38 % / 0.55 % | 3.07 | 0.522 | 0.555 |
| DRAWING | IT | end `e` | 0.14 % / 0.55 % | -3.12 | 0.447 | 0.454 |

No unit passes the decision rule. The closest case is start `aii` against green in ZL (p 0.06 / 0.078), which does not reach 0.025 and has no IT counterpart (the IT top unit is different).

### 3. Global classifier

| trait | transcr. | gain (bits/page) | mean of null | p quire x lang. | p bifolio |
|---|---|---:|---:|---:|---:|
| GREEN | ZL | -1.660 | -1.717 | 0.414 | 0.678 |
| GREEN | IT | -1.695 | -1.719 | 0.467 | 0.724 |
| DRAWING | ZL | -1.541 | -1.939 | 0.055 | 0.047 |
| DRAWING | IT | -1.367 | -1.891 | 0.024 | 0.031 |

Every gain is negative: the classifier predicts the trait *worse* than the plain trait frequency, exactly as in the Codex blue/red results (gains -1.19 to -1.61 there). No trait passes 0.025 in both families in ZL. The single IT value below 0.025 (drawing, quire x language 0.024) fails the bifolio family (0.031), has a negative gain (the null mean is -1.89, so the p reflects an unbalanced null, not predictive skill), and has no significant ZL counterpart; with 8 such tests it is not evidence of a link.

Currier language control: gain **+0.674 bits**, p = 0.002 (27 B pages) - the only positive gain, as expected since Currier language depends on the text by definition. It also reproduces the Codex published control (+0.67, p 0.002) exactly.

## Power

| test | trait | 60/10 or 5/1 | 40/10 or 3/1 | 30/5 or 2/0.5 |
|---|---|---:|---:|---:|
| word | GREEN | 0.99 | 0.56 | 0.61 |
| word | DRAWING | 0.97 | 0.69 | 0.46 |
| affix | GREEN | 1.00 | 1.00 | 0.99 |
| affix | DRAWING | 1.00 | 1.00 | 1.00 |
| global | GREEN | 0.20 | 0.00 | 0.00 |
| global | DRAWING | 0.975 | 0.625 | 0.40 |

A fictitious colour word present on 60 % of trait pages and 10 % elsewhere is detected in 97-99 % of trials (the original blue test: 96 %); the affix test sees a marker carried by 2 words in 100 with 99-100 % power. A weak link (word on 30 % vs 5 %) would often be missed by the word test (46-61 %), as in the original study. The global classifier has little power (0-20 % for green, 40-97.5 % for drawing at the same levels), as in the Codex study - the word-level test is the primary one.

## Verdict

**Q59 is closed for the two named traits: no link found.** With the same method and sample as the Codex blue/red study, neither the green share nor the drawing size of a herbal page is announced by a word, a word start or a word end beyond chance: no p reaches 0.025 in both permutation families in ZL in any of the six tests, all global gains are negative, and the IT top units/words differ from ZL. The exact replication of the original blue/red results validates the pipeline. The result does not extend to root, leaf or flower *shapes*, which need judgement on the image, nor to the meaning of any word. A link weaker than the power table would still be invisible.

## Limitations

- Paint may have been applied by another hand, later than the text; a text may describe a plant without naming its colour or size.
- Green at 900 px includes greenish parchment stains; drawing size is a painted-area proxy, not the geometric extent of the drawing.
- Two traits, whole words and 1-3 sign starts/ends only: a trait noted by several different words, or inside a word, would be missed.
- Illumination varies between captures; the median split is relative to this sample.

## Files

- `PRE-REGISTRATION.md` - fixed traits, thresholds, tests, decision rule and controls.
- Codex files fetched from `github.com/alxbouchard/voynich-research` (main): `research/2026-12-09-mots-et-couleurs/{PROTOCOLE.md, couleurs.py, lien.py, lien_mot.py, lien_affixe.py, COULEURS.json}`, `voynich_resources/yale/image_index.json`, `research/2026-12-08-message-ou-generateur/commun.py`.
- `src/measure_traits.py` - pixel traits; `src/q59_tests.py` - the three test families; `src/download.py` - image download; `src/codex/` - the Codex files fetched for this workstream; `src/orig/` - the original scripts with only the data path changed (replication).
- `data/traits.json`, `data/trait_thresholds.json`, `data/img900/` (119 images), `data/q59_mot.json`, `data/q59_affixe.json`, `data/q59_global.json` (plus the auxiliary `q59_global_it.json` and `q59_global_obs.json`), `data/q59_calib.json`, `data/repl_mot.json`, `data/repl_affixe.json`, `data/repl_global.json`.