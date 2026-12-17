# Q61 - Zodiac: label form vs ring of its figure, and figure stance

Voynich assault, wave 21, workstream Q61. 2026-12-17.
Folder: `wave21/q61/`. Status: ring clause closed (negative); stance clause not closable from text.

## Résumé (français)

La question Q61 du projet Codex (zodiaque : lien entre forme d'étiquette et anneau ; tenue des figures) est reprise avec deux transcriptions. L'inventaire des anneaux est reproduit exactement (299 étiquettes, 290 lisibles, 107 sur l'anneau intérieur) et le test de forme est refait à l'identique : aucune unité de forme (mot, débuts, fins) n'est liée à l'anneau, ni en ZL (p = 0,50) ni en IT (p = 0,84), avec une réplication indépendante sur la lecture de Takahashi aux mêmes loci. Seule la longueur diffère : les étiquettes de l'anneau intérieur sont plus courtes de 0,83 signe en ZL (p = 0,0015) et de 0,88 en IT (p = 0,0014) ; c'est compatible avec la mise en page, que le texte seul ne permet pas de trancher. La tenue des figures n'existe pas dans les transcriptions : seul f71v est décrit (3 nues, 12 vêtues, exactement le relevé des lecteurs IA). Deux pages sur cinq relevées mélangent les tenues ; avec 27 étiquettes, la puissance n'est que de 20-23 %. Des images et une expertise indépendante seraient nécessaires : rien de plus ne peut être conclu du texte.

## 1. Question and sources

Q61 of `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, taken from `docs/PISTES.md` (Mots et dessins) and summarising the Codex study `research/2026-12-11-zodiaque-anneaux` of https://github.com/alxbouchard/voynich-research:

> Zodiac: no link between label form and ring of its figure; figure stance varies too little within a page to test.

Two clauses: **A** - is a zodiac label's form related to the ring its figure sits on? **B** - can figure stance (dressed vs naked) be tested against label form?

Sources read (all fetched read-only into `data/`): PISTES.md; the Codex report, protocol, RESULTATS.json, ANNOTATIONS.json, reader files and scripts; the etiquettes module defining the unit family. Our own `wave1/b2-zodiac/REPORT.md`, `wave3/b3-labels/` and `wave4/b4-label-registers/` were read for the label conventions.

## 2. Data

- Shared transcriptions (read-only): `ZL3b-n.txt` (Zandbergen-Landini EVA, v3b), `IT2a-n.txt` (Takahashi EVA-T, v2a), `GC2a-n.txt` (v101).
- Zodiac pages f70v2-f73v, label loci tagged `Lz` (IVTFF).
- Ring assignment can only come from the ZL transcriber comments (inner / outer / middle / top row / central). IT2a and GC2a have no ring comments; no other transcription records rings.
- **New alignment fact**: the IT2a and ZL3b zodiac label inventories are identical - 299 loci, same (page, locus) set, same order. Rings were therefore transferred to IT by locus. This is a genuine second reading of the text, but not an independent ring annotation. The label segmentation is shared too.
- Stance words in the transcriptions: only f71v comments in ZL ("One is naked, four are clothed" for the inner/middle ring; "Two are naked, eight are clothed" for the outer). IT2a and GC2a contain none.

## 3. Design

Full design in `PRE-REGISTRATION.md` (two addenda: IT replication; EVA-T alphabet rule), written before the corresponding statistics. In brief:

- Units from the first word w: `w`, prefixes and suffixes of 1-3 signs; unit kept with at least 5 carriers. Primary contrast inner ring (107 readable ZL labels) vs the rest (183).
- **A1** = Codex's max-unit statistic (largest -log10 two-sided hypergeometric p over units), within-page ring permutation, 5,000 draws. **A2** = sum of squared hypergeometric z over units, 10,000 draws. **A3** = mean label length in signs, 10,000 draws, plus a sign test over pages. **A4** (descriptive) = length vs angular gap to the nearest neighbour on the same ring.
- Confirmatory family A1, A2, A3 (Bonferroni 0.0167); power by injecting a synthetic unit; negative control by permuting ring across pages.

## 4. Results

### 4.1 Ring inventory reproduced

299 Lz labels on the 12 pages: 108 inner, 190 elsewhere, 1 central star; 290 readable after the exclusion rule (107 inner, 183 rest) - identical to the Codex protocol (108/190) and result (290 labels, 107 inner). Our parser was written independently from the shared ZL file.

### 4.2 No form-ring link (A1, A2), in two transcriptions

| Test | ZL | IT replication | Codex published |
|---|---|---:|---:|
| A1 max-unit p | **0.5005** | **0.8446** | 0.5047 |
| Top unit | fin `edy`, 8 inner vs 3 rest (raw p 0.031) | fin `al`, 15 vs 13 (raw p 0.072) | fin `edy`, 8 vs 3 |
| A2 sum z^2 p | **0.9075** (obs 46.6) | **0.7256** (obs 57.5) | - |

No unit of form distinguishes the inner ring in either reading. The top ZL unit is the same as in the Codex study, with the same carriers and raw p; its permutation p is ~0.5 because 65 units were tried. IT, an independent reading of the same labels, finds nothing either. The negative control (ring permuted across pages, A1) gives p = 0.263: the stratified test is not hiding a page-level artifact.

### 4.3 The only ring-linked feature is length (A3), in two transcriptions

| Measure | ZL | IT replication | Codex published |
|---|---:|---:|---:|
| Mean signs inner / rest | 6.08 / 6.92 | 6.04 / 6.91 | 6.08 / 6.92 |
| Difference | -0.834 | -0.877 | -0.84 |
| Permutation p (two-sided) | **0.0015** | **0.0014** | 0.0028 |
| Pages with inner shorter | 9 of 12 (sign p 0.146) | - | - |
| Words per label inner / rest | 1.10 / 1.21 (p 0.087) | - | - |

The length deficit of inner-ring labels is the only reproducible ring effect. It clears the Bonferroni threshold in both transcriptions, but it is not consistent page by page (9/12, sign test not significant), and it is exactly what layout would produce: the inner ring is a smaller circle. Note that A2 (my aggregate) turned out **less** powerful than A1 for a sparse injected unit (below), so its null result adds little.

### 4.4 Layout diagnostic (A4, descriptive)

Mean angular gap to the nearest label on the same ring: inner 68.6 clock-minutes, middle 48.0, outer 41.6, top row 30.0; mean length 6.08, 6.84, 6.93, 7.0. The inner ring has the *largest* angular spacing and the *shortest* labels. The registered global Spearman test gives rho = 0.187, p = 0.59: no detected association between available angular space and length. Per ring (descriptive only): outer +0.37 (n=153), inner +0.34 (n=107), middle +0.19 (n=25), top -0.70 (n=5). The global statistic mixes between- and within-ring variation, so this is weak either way. Arc length = radius x angle, and radii are not in the text: the layout explanation can be neither confirmed nor excluded from text alone.

### 4.5 Power and controls

Power (share of 200 trials detected) for A1, ZL, against an injected unit:

| Unit carried by | This run | Codex |
|---|---:|---:|
| 40% / 5% | 1.00 | 1.00 |
| 25% / 5% | 0.94 | 0.95 |
| 15% / 3% | 0.605 | 0.58 |

A2's power for the same injected unit is 0.53 / 0.01 / 0.00: summing z^2 dilutes one sparse signal across 65 units. The A1 machinery is the sensitive one, and it would have seen a moderate unit-level link (25%/5%) 94% of the time. What Q61-A establishes is therefore the absence of a unit-level link of moderate or large size; a 15%/3% link could be missed.

### 4.6 Part B - figure stance

**What the text says.** Only f71v: 1 naked + 4 clothed on the inner/middle ring, 2 naked + 8 clothed on the outer ring. That is 3 naked and 12 clothed. The two Codex AI readers, on f71v alone, agreed on exactly 12 clothed and 3 naked figures. No other page's stance can be obtained from any transcription.

**What the Codex reader data contain.** 89 figures annotated on 5 of the 12 pages; 84 read by both readers, 83 agree (98.8%). Three of those five pages are uniform (f70v2 all naked, f71r all dressed, f72r1 all naked); only f70v1 (7/5) and f71v (12/3) mix. After keeping agreed figures on mixed pages: 27 labels. Seven pages have no stance data at all.

**Power extrapolation** (design calculation on the real unit matrix, stance minority 0.3, injected unit 40%/5%, units refiltered per subsample):

| Scenario | Labels | Power |
|---|---:|---:|
| 2 mixed pages (Codex sample) | 27 | 0.20 |
| 5 mixed pages | 54 | 0.49 |
| 12 mixed pages | 130 | 0.95 |
| 40% of pages mixed, 5 pages | ~120 | 0.48 |
| 40% of pages mixed, 12 pages | ~290 | 0.95 |

With the actual mixed-page sample the test has ~20% power: it cannot detect even a strong stance-linked unit. Adequate power would need roughly 130+ labels from mixed pages, i.e. per-figure stance on essentially all 12 pages - and the readers would still be AI runs of the same model, not independent experts.

## 5. What is established, what is missing

**Established.**
1. Ring inventory exactly reproduced from ZL.
2. No association between ring and label-form units in ZL (replication, p = 0.50) or in IT (independent reading, p = 0.84).
3. Inner-ring labels are shorter, by ~0.85 sign, in both transcriptions (p = 0.0015 / 0.0014); the effect is not consistent page by page and is layout-compatible.
4. Stance is absent from all transcriptions except the f71v ring-level comment, which agrees exactly with the AI readers' f71v totals.
5. Only 2 of 5 annotated pages mix stances; at 27 labels the stance test has ~20% power.

**Missing.**
- For the length clause: ring radii from the drawings (to settle layout vs content) - not obtainable from text.
- For stance: per-figure stance on the 7 unannotated pages (requires the images); independent expert annotators (the two readers are runs of one AI model); and pages that actually mix both stances - a property of the manuscript, unknown until annotated.

## 6. Verdict on Q61

- **Clause A (label form vs ring): closed, negative.** No form-unit link in two transcriptions; the sole ring-linked feature is label length, which text cannot attribute to content or layout. The Codex conclusion replicates.
- **Clause B (figure stance): remains open and cannot be closed from text alone.** Stance is a drawing property; the gap is data (images, independent readers, mixed pages), not method.

Proposed status in the map: keep Q61 "partial", with clause A answered and clause B explicitly data-blocked.

## 7. Files

- `PRE-REGISTRATION.md` - registered tests, addenda (IT replication, EVA-T alphabet).
- `src/parse_rings.py` - ring inventory from ZL.
- `src/analyze.py` - A1-A4, power, controls (`data/analysis_output.json`).
- `src/it_replication.py` - IT replication (`data/it_replication.json`).
- `src/stance_power.py` - stance power extrapolation (`data/stance_power.json`).
- `data/labels_rings.json` - 299 ZL labels with ring, clock, words.
- `data/PISTES.md`, `data/CODEX_zodiaque-anneaux_RAPPORT.md`, `data/codex_*` - fetched Codex sources.
