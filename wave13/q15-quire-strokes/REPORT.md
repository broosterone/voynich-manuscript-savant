# Q15 - Small strokes under quire marks 1 and 3: a separate geometric control

Wave 13, workstream q15-quire-strokes. Date: 2026-12-16.

## Resume (francais)

**Question.** Les petits traits vus sous les marques des cahiers 1 et 3 appartiennent-ils a la page qui porte la marque, ou a une feuille visible en dessous ? **Source.** Etude 148 du depot alxbouchard/voynich-research (PISTES.md, apres l'etude 148). **Donnees.** Sept vues IIIF natives de Yale (MS 408) : d02/d03 (marque 1), d07/d08 (marque 3), d05/d06 (controle positif connu), d04. **Methode.** Reimplementation de l'enregistrement par transformation de similitude de l'etude 148 (hautes frequences, correlation de Pearson, fenetre d'ajustement puis fenetre de controle conservee), avec pre-enregistrement et controles. **Resultats.** La methode reproduit le controle publie (0,954 contre 0,962). Pour la marque 3, la correspondance geometrique est etablie (ajustement 0,992, controle 0,929, decalages <= -0,015) : le point et le trait sont partages par les vues f23v et f24v. Pour la marque 1, le resultat est partiel (ajustement 0,841 < 0,90 ; controle 0,935) ; une recherche exploratoire retrouve les deux traits avec 0,97 et 0,96 sous une translation coherente. Le controle negatif echoue (controle -0,08). Aucune repetition de type reclame n'apparait dans les transcriptions. **Limites.** Inspection non visuelle ; la couche physique exacte reste ambigue. **Prochain test.** Photos en lumiere rasante avec feuilles soulevees une a une.

## 1. Question and source

Q15 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (from Codex study 148,
`docs/PISTES.md`, "Apres l'etude 148"):

> "De petits traits sous les marques des cahiers 1 et 3 demandent un controle
> geometrique separe avant toute hypothese d'ordre."

Small strokes under quire marks 1 and 3 need a separate geometric control before any
hypothesis about page order. The original context is study 148 of
https://github.com/alxbouchard/voynich-research (French): a review of bottom margins
looking for catchwords (reclames). Its notes say the stroke seen on d02 (f7v) is on the
leaf underneath the mark page, and that the dot and stroke of d07 (f23v) are visible
again on d08 (f24v).

## 2. Data

Native-resolution IIIF crops from Yale University Library, Beinecke MS 408
(`collections.library.yale.edu`), saved in `data/`:

| id | folio | image id | region (x,y,w,h) | role |
|---|---|---|---|---|
| d02 | f7v | 1006089 | 2092,3560,299,136 | small view, mark 1 |
| d03 | f8v | 1006091 | 2097,3397,381,301 | quire mark 1 |
| d07 | f23v | 1006119 | 2407,3508,251,185 | small view, mark 3 |
| d08 | f24v | 1006121 | 2396,3402,332,293 | quire mark 3 |
| d05 | f16v | 1006105 | 2330,3495,370,235 | positive control |
| d06 | f17v | 1006107 | 2317,3479,368,234 | positive control |
| d04 | f8v | 1006091 | 2042,2959,348,222 | context (dark dots under a word) |

The manifest of all 213 Yale photographs is in the shared data directory; folio-to-image
IDs were taken from it.

## 3. Method

The geometric control reuses the procedure described in study 148's METHODS.md:
high-pass shade (positive part of the grayscale difference between gaussian blurs of
sigma 10 and 1), a similarity transform with linear part `(1+k, -t); (t, 1+k)` about the
fit-patch centre, bilinear sampling and Pearson correlation, refined by Nelder-Mead from
multi-scale FFT normalized-cross-correlation starts. Fit and check windows are
different ink features; the transform is estimated on the fit window only and then
applied unchanged to the check window. Implemented in `src/registration.py` and
`src/run_q15.py`.

Window selection and decision thresholds were pre-registered in
`PRE-REGISTRATION.md` before any target correlation: mechanical component rule,
`fit >= 0.90`, `check >= 0.90`, check at least 0.50 above every +/-40 px shift
control, `|k| <= 0.20`, `|t| <= 0.20`, and only if the positive control passes and the
negative control does not.

## 4. Controls and method validation

Positive control C1 (d06 -> d05, boxes published by study 148):

| | dx | dy | k | t | fit | check | worst right shift |
|---|---|---|---|---|---|---|---|
| study 148 | 9.0 | 2.75 | -0.002 | 0.007 | 0.958 | 0.962 | -0.071 |
| this run | 9.09 | 2.73 | -0.004 | 0.0095 | 0.961 | 0.954 | -0.069 |

The four shift controls also agree with the published right-hand values within 0.01.
The method is sensitive at the level of the known pair.

Negative control C2 (d02 -> d05, unrelated views, same window rule): fit 0.737,
check -0.079 (shifts -0.031, -0.049, -0.190, +0.304). It fails, so the procedure is not
trivially correlating any two parchment photographs.

## 5. Results

### 5.1 Quire mark 3 (d07 -> d08) - supported

Pre-registered windows from the Otsu rule: fit (154,76,177,111) = the stroke,
check (107,80,128,100) = the dot.

- Transform: dx = -8.84, dy = 90.73, k = 0.0014, t = 0.0170.
- fit = 0.992, check = 0.929; shift controls: -0.227, -0.221, -0.080, -0.014.
- Secondary run with the percentile rule: fit 0.993, check 0.924; same transform
  (dx -8.83, dy 90.73, k 0.0006, t 0.0172).
- All pre-registered criteria pass. Both features of d07 are found in d08 under one
  transform. The predicted regions contain real ink in d08: a 54-px component at
  x 103-112, y 175-183 (dot) and a 113-px component at x 151-163, y 172-195 (stroke).
- In page coordinates the same ink sits about 20 px left and 15 px higher in the d08
  photograph than in the d07 photograph, a plausible change of view geometry.

This is the separate geometric control Q15 asked for: the dot and stroke under mark 3
are shared by two photographs of different pages. They are not demonstrably on the
quire-mark page and cannot be read as part of the mark or as a catchword.

### 5.2 Quire mark 1 (d02 -> d03) - partial

- The Otsu rule selects edge-region components (fit 230,63,263,95; check 219,80,230,101
  after the pre-registered disjointness clipping), not the strokes.
- Transform: dx = -11.51, dy = 146.66, k = 0.0074, t = -0.0133.
  fit = 0.841 (below the 0.90 bar), check = 0.935; shift controls: 0.135, 0.001,
  0.058, -0.153.
- Secondary percentile rule: underdetermined. The lower stroke touches the crop
  boundary, so only one non-border component remains.
- Exploratory single-feature matches (not a validated transform, because with one
  feature the transform is underdetermined): the upper stroke box (120,63,144,111)
  matches in d03 with NCC 0.974 (scale 1.05) and 0.963 (scale 1.00), centre (121,234);
  the lower blob (122,117,159,142) matches with 0.964 (scale 1.05) and 0.954
  (scale 1.00), centre (123,271). The implied translations, (-11,147) and (-17.5,141.5),
  differ by 6.5 px in x and 5.5 px in y, so they are only approximately one transform.
  The d03 ink at the stroke prediction is a pair of components, 48 px at x 118-126,
  y 217-233 and 39 px at x 116-122, y 234-252.

Verdict: one rule is partial, the other underdetermined; the exploratory matches are
consistent with the same cross-view sharing as mark 3 but do not meet the
pre-registered bar.

### 5.3 Text-only check

A catchword repeats the first word(s) of the next page at the foot of the previous one.
In ZL3b, the last words of f8v (`... chear daiin`) have no 1-, 2- or 3-word match with
the first words of f9r (`tydlo choly cthor ...`), and the last words of f24v
(`... otchol odaiim`) have no match with the first words of f25r
(`fcholdy soshy daiin ...`). Nothing in the text supports reading these strokes as
catchwords.

## 6. Limitations

- No visual inspection was possible for this subagent: all judgments are computational
  on pixel data. I cannot distinguish "ink on the leaf underneath" from "ink on the
  mark leaf seen from two angles"; the control shows the strokes are shared across
  views, not which physical layer they occupy.
- Correlation is not a false-match rate. Two parchment photographs can correlate by
  chance; the controls reduce but do not eliminate this.
- IIIF JPEG crops may be re-encoded relative to the JPEGs used by study 148, although
  the positive control reproduces their numbers.
- The d02 crop cuts one stroke at the boundary; the q1 pair is partly underdetermined.
- The physical nesting of the gathering was not verified (no sewing or collation
  inspection); no page-order claim is made.

## 7. Next test

To settle the layer question, the image data needed would be:

1. Wider native crops fully containing both strokes with margin (e.g. f7v around
   2042-2492 x 3480-3780; f8v around 2050-2600 x 3350-3720; the same for f23v/f24v),
   so the mechanical two-window rule can select the strokes themselves.
2. Raking-light photographs of the bottom edges with leaves lifted one by one, so
   each layer is photographed in isolation; the strokes can then be assigned
   physically rather than by correlation.
3. A human-annotated overlay marking each stroke in both views, to test the transform
   on the actual strokes instead of mechanically selected components.

Until then, no hypothesis about page order should use these strokes.

## 8. Files

- `PRE-REGISTRATION.md` - thresholds and window rules, written before target runs.
- `src/registration.py` - similarity registration (validated on the control).
- `src/run_q15.py` - pre-registered runner (primary and secondary rules).
- `src/q1_template_match.py` - exploratory single-feature matches for mark 1.
- `src/catchword_check.py` - text-only catchword check.
- `data/registration_q15.csv`, `data/registration_q15_percentile.csv` - numeric results.
- `data/q1_template_match.txt`, `data/catchword_check.txt`,
  `data/d08_predicted_regions.txt` - supporting output.
- `data/*.jpg` - the seven Yale IIIF crops.

Reproduce: `cd wave13/q15-quire-strokes && python3 src/run_q15.py primary && python3 src/run_q15.py percentile && python3 src/q1_template_match.py && python3 src/catchword_check.py`.
