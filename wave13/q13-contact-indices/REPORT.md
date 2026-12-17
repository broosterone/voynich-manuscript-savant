# Q13 - Contact indices between leaves: can known marks be recovered first?

Workstream Q13, wave 13, 2026-12-16. Folder `wave13/q13-contact-indices/`.
Pre-registration: [PRE-REGISTRATION.md](PRE-REGISTRATION.md), written before any measurement.
No word of the manuscript is assigned a meaning anywhere in this work.

## Résumé (français)

**Question :** les huit contacts entre feuilles qui départagent deux ordres proposés pour le cahier 13 exigent des indices de contact matériels ; peut-on d'abord retrouver des marques déjà signalées ailleurs ? **Source :** docs/PISTES.md (après l'étude 150) et research/2026-12-15-les-deux-moities (alxbouchard/voynich-research). **Données :** 14 bandes de bord intérieur du cahier 5 téléchargées depuis Yale IIIF, les rapports des études 148-150, la page sp_origin de Zandbergen. **Méthode :** pré-enregistrement ; appariement automatique des masques de couleur sur 49 paires témoins ; analyse de puissance sur les 120 ordres séquentiels. **Résultats :** la continuité documentée 33v-40r n'est pas retrouvée (rang 6/49 en couleur, 41/49 en bleu, 6 % des décalages circulaires témoins l'égalent ; rang 49/49 dans la bande documentée en contrôle après coup). Aucune marque de classe B (entre feuilles distinctes) n'a de coordonnées publiées. Pour départager les tableaux 14 et 15, il faut une sensibilité q >= 0,5 avec <= 5 % de faux positifs ; un ordre unique à 95 % exige q = 1 à p = 0,01. **Limites :** les transferts documentés datent de la reliure actuelle ou du numérotage, donc d'après le réordonnancement. **Prochain test :** faire annoter dix emplacements de transfert, puis acquérir lumière rasante et UV sur les feuilles appariées.

## 1. Question and source

Q13 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (repo state: open; our status before this wave: not addressed):

> S150: the eight matches that distinguish two page orders need contact indices between leaves; can known contact marks be recovered on other quires first?

Original source, fetched 2026-12-16 from `alxbouchard/voynich-research`:
`docs/PISTES.md`, section "Après l'étude 150" - "Les huit rapprochements qui distinguent les deux ordres demandent des indices de contact entre feuilles. Avant d'examiner ces empreintes éventuelles, vérifier sur d'autres cahiers qu'on sait retrouver des formes déjà signalées."
Supporting study: `research/2026-12-15-les-deux-moities/` (RAPPORT.md, PROTOCOLE.md, METHODS.md, resultats/contacts.csv, resultats/orders.csv).

The study's own protocol is explicit about the limit: mirror pigment deposits "demandent un contrôle photo différent. Ils ne sont pas testés dans ce dossier. Toute procédure de recherche automatique de ces marques devra d'abord reconnaître des cas documentés sur d'autres feuilles."

## 2. What a contact index can and cannot show

Study 150 established the combinatorial part. In the sequential ("singulion") model of quire 13's five sheets, an order gives 9 openings: 5 conjugate openings that every order shares, plus 4 variable between-sheet openings out of 20 possible directed pairs. Each variable pair occurs as an opening in 24 of the 120 orders. Given k genuine contacts, (5-k)! orders remain: 120, 24, 6, 2, 1 for k = 0..4 (verified against `orders.csv`; reproduced in `src/contact_power.py` by assertion). The eight discriminating pairs are the 4 between-sheet openings of Table 14 (82v-78r, 81v-75r, 84v-76r, 83v-79r) versus the 4 of Table 15 (83v-77r, 82v-79r, 80v-75r, 84v-78r).

A mark constrains an order only if it formed while the book was in that order. I therefore classify marks before any measurement:

- **Class A** - the two halves of one folded sheet (conjugate faces). They touch whenever the sheet is closed. No information on sheet order.
- **Class B** - facing surfaces of two different leaves (adjacent in a stack). The only class that constrains order.
- **Class C** - non-facing surfaces of different leaves; possible only under unusual pressing or rebinding.

Documented marks found in the sources:

| Mark | Pair | Class | Source | Status |
|---|---|---|---|---|
| K1 | f33v-f40r pigment continuation across the fold | A | BOTANIQUE.md; Layfield & Davis paras 7-10; Pelling | documented, coordinates in Codex crops |
| K2 | blue paint transfers onto "opposite pages" | B | Zandbergen, voynich.nu/extra/sp_origin.html | "mainly dark blue ... consistent with the present binding", no coordinates, piecemeal by Pelling |
| K3 | red paint contact transfer f78v-f81r | A | Pelling, ciphermysteries.com/voynich-codicology | claimed, figure only |
| K4 | greyish traces on facing pages, quire 13 | B | study 150 RAPPORT | no coordinates |
| K5 | ink mark shared between 24v and 23v at the block edge | C | our study 149 | recovered at 3.61 px error, 5/5 calibration controls; dates to the numbering episode |

The dating problem is decisive. K2 is reported as consistent with the present binding, and Zandbergen's reconstruction places the painting after the reordering and shortly before the present-order binding. K5 dates to the quire numbering. So every documented mark is plausibly *younger* than the reordering that Tables 14/15 try to reconstruct. Recovering such a mark proves sensitivity, but a recovered mark of that age is a false positive for order reconstruction.

## 3. Data

- Yale IIIF still images of Beinecke MS 408 (manifest in `tmp/voynich-2026-12-16/manifest.json`, 213 canvases, image sizes 1030-9078 px wide). Downloaded: 14 inner-edge strips of quire 5 (`data/strips/`, 650 px wide from the gutter side, full height): 33v-39v right edges (towards the fold) and 34r-40r left edges.
- Codex documents listed above; Zandbergen's special-topics page; Pelling's codicology page.
- This workspace's study 149 report and wave4/d3-page-order (D3 handles page order from text similarity only, per the map note).

## 4. Method

### P1 - pre-registered recovery test for the documented class-A mark K1
Criterion S1a: (33v, 40r) ranks top 3 of 49 in a colour-mask matching. S1b: same with a blue mask. S1c: its score exceeds 95% of its own scores under 200 circular shifts. Details: `PRE-REGISTRATION.md`; code `src/p1_pigment_control.py`; raw output `data/p1_results.json`.

### P2 - a known class-B mark
Not runnable here: no published coordinates for K2 or K4, and K3 is class A. Declared in advance. What would be needed is listed in section 7.

### P3 - decision power (model-based)
With detector sensitivity q and false-positive rate p per examined pair, the likelihood decision over the 120 orders was simulated (20,000 runs per cell, seed 20261216; `src/contact_power.py`, `data/p3_power.json`). Reported: probability of the unique correct order, and probability of choosing Table 15 when Table 14 is true (and conversely).

## 5. Results

### P1: the documented mark is not recovered - negative
- S1a **failed**: 33v-40r ranks **6 of 49** (colour-mask score 0.6084). Above it: 36v-37r 0.6927 (a conjugate fold pair), 39v-34r 0.6585, 33v-34r 0.6495 (these two are facing pages in the present binding), 33v-39r 0.6461, 38v-39r 0.6097.
- S1b **failed**: 33v-40r ranks **41 of 49** with the blue mask. The blue mask is degenerate: the top five scores are all >= 0.948, so it carries almost no contrast.
- S1c **failed**: 200 circular shifts of 40r reach or exceed the true score in **6.0%** of draws (pre-registered limit 5%); null mean 0.5146, q95 = 0.6084 = the true score exactly.

Post-hoc diagnostic (**not** pre-registered, cannot change the verdict): restricting to the top 1050 px that the Codex documents, 33v-40r ranks **49 of 49** (score 0.4703). The failure is not caused by dilution over the rest of the page.

Honest reading: a naive colour-mask correlator is not a valid recovery procedure for K1. It does score some *other* fold pairs first, which shows colour similarity alone tracks paint amounts and themes rather than transfer geometry. No claim is made that the Codex's documented continuation is wrong - only that this automatic procedure does not recover it.

### P2: not runnable
The positive-control set for class B is empty in the published record. This is the central finding of the wave: Q13 cannot yet be answered yes, because no known class-B contact mark has both coordinates and a pre-reordering date.

### P3: how good must recovery be?
Probability of the unique correct order (strict; ties count as failure) for selected cells:

| q \ p | 0 | 0.01 | 0.05 | 0.1 |
|---|---:|---:|---:|---:|
| 0.5 | 0.122 | 0.119 | 0.055 | 0.050 |
| 0.7 | 0.240 | 0.340 | 0.287 | 0.225 |
| 0.8 | 0.512 | 0.503 | 0.441 | 0.314 |
| 0.9 | 0.654 | 0.646 | 0.595 | 0.532 |
| 1.0 | 1.000 | 0.987 | 0.912 | 0.761 |

Smallest q reaching 95% at p = 0.01 is **q = 1.0**. Full-order recovery is hard because misses leave structural ties: with k of 4 contacts, (5-k)! orders stay tied.

For the pairwise decision that the eight contacts actually pose (Table 14 vs 15):

| q \ p | 0.01 | 0.05 | 0.1 |
|---|---:|---:|---:|
| 0.2 | 0.015 | 0.096 | 0.185 |
| 0.5 | 0.003 | 0.014 | 0.053 |
| 0.7 | 0.000 | 0.003 | 0.009 |
| 0.9 | 0.000 | 0.000 | 0.001 |

Wrong choice probability between Table 14 and 15. So distinguishing the two published tables needs roughly q >= 0.5 with p <= 0.05, and q >= 0.9 with p <= 0.1. False positives dominate: at q = 1, p = 0.1 the unique-order rate is still 0.761.

## 6. Limitations

- P1 tests class-A pigment continuity at one documented pair with one observer-free procedure; its negative does not bound expert visual recovery at native resolution, nor structure-aware matching.
- The 49-pair decoy set comes from one quire; page themes repeat inside a quire, which inflates decoy scores.
- The blue mask has no usable contrast in these JPEG strips; colour JPEG chroma near the gutter is unreliable.
- No class-B mark with coordinates exists, so no direct positive control for the actual signal could be run.
- P3 assumes independent detections with constant (q, p); physical transfers may cluster and correlate.
- Nothing here dates any transfer; the dating argument in section 2 rests on Zandbergen's reconstruction and on study 149.

## 7. Next test - exactly what is needed

1. **Annotated class-B references.** Ask Zandbergen/Pelling (or any conservator with the Beinecke files) for at least 10 documented transfer locations with folio and region coordinates, separated into class A and class B. Without coordinates, no recovery procedure can be validated.
2. **The right image data.** The available Yale IIIF set (213 images, standard flat colour light) shows pigment but cannot separate a surface deposit from designed paint. Needed: raking-light and UV-fluorescence captures of both sides of every leaf of quire 13 and of a control quire, registered at native resolution; plus the gutter position of each page. Multispectral capture would identify the blue pigment.
3. **A dating criterion.** Conservation records of the present binding, and any evidence of transfers on pairs that are not adjacent in the present binding. A transfer only counts for order reconstruction if it can be shown to predate the reordering.
4. **Then, and only then**, the eight contacts could be examined with the P3 requirement (q >= 0.5 at p <= 0.05 for the pairwise decision; q = 1 at p = 0.01 for a unique order).

## Files

- `PRE-REGISTRATION.md` - criteria fixed before measurement
- `src/p1_pigment_control.py` - P1 matcher and controls; `src/p1b_band_diagnostic.py` - post-hoc band check
- `src/contact_power.py` - P3 simulation
- `data/p1_results.json`, `data/p3_power.json` - raw outputs
- `data/strips/` - 14 Yale IIIF inner-edge strips (quire 5), downloaded 2026-12-16
