# Q14 - Stacking marks - REPORT

Workstream Q14 of the Voynich assault, wave 13. 2026-12-16.
Question taken from the French open-question map of the Codex project
(alxbouchard/voynich-research), entry Q14, sourced from docs/PISTES.md
("Apres l'etude 149") and from research/2026-12-15-au-bord-du-cahier/RAPPORT.md
(study 149, "Le trait d'encre qui depasse du cahier").
Text-only run: this report makes no claim about image content. No word is assigned a meaning.

## Resume (francais)

Question : les marques au bord renseignent-elles sur l'empilement au moment de la
numérotation, et un dessin qui traverse le pli du parchemin peut-il indiquer des pages
travaillees cote a cote ? Source : etude 149 du depot Codex, docs/PISTES.md.
Donnees : collation de Layfield & Davis 2026, manifeste IIIF de Yale, transcriptions
ZL/IT/GC, tables numeriques de l'etude 149.
Methode : modele combinatoire des contacts de pages dans un cahier (familles "livre" et
"tas"), catalogue des plis avec tests de symetrie (lignes, longueur moyenne) pre-enregistres,
audit numerique de l'etude 149.
Resultats : aucune disposition en livre ne produit le contact 24v-23v ; un empilement en
tas le produit dans 1/8 des cas (exactement autant pour 8v-7v, mesure a 10 px et rejete) ;
les cinq traversements de pli cites par l'article sont tous du meme cote (F1, interieur vers
le haut ; p binomial = 0,0625) ; aucune evidence de symetrie textuelle a travers les plis
(p >= 0,16 ; seuil de taille d'effet non atteint) ; les nombres publies de l'etude 149 se
reproduisent exactement, mais la marge sur le seuil est faible (3,61 px pour un seuil de 6,
leurre a 7,62 px).
Limites : pas de jugement visuel sur les images ; points manuels d'un seul lecteur IA.
Prochain test : l'inspection d'image decrite a la section 6 (tranches de bord des paires
candidates, avec temoins non conjoints).

## 1. Question and source

Codex open question Q14:

> S149: edge marks would inform the stacking at numbering time; a drawing crossing the
> parchment fold raises the question of pages worked side by side.

Context from study 149 (translated): the ink marks at the edge [of the quire] would inform
about the stacking at the moment of numbering; a drawing crossing the parchment fold
raises another question, that of the pages the artisan could have worked on side by side.
Study 149's closing paragraph adds: an illustration crossing the fold during manufacture
would provide another kind of clue, allowing us to separate what was designed on one sheet
from the way readers were meant to turn pages.

Study 149 measured whether one displacement of the parchment can re-establish two ink
contacts: the quire-number mark on f24v with a lower trace on f23v, and the candidate on
f8v with f7v. With translation-only alignment and a 6 px threshold on the 2014 Yale
series, only 24v-23v passes (3.61 px); f8v-f7v fails (10.0 px); the closest decoy,
f32v against f23v, gives 7.62 px.

## 2. Data

- Collation: Table 5 (Voynich) of Layfield & Davis 2026, "Singulion Structure and the
  Voynich Manuscript", Digital Medievalist 19, extracted from the HTML edition
  (src/singulion_openedition.html). 20 quires; quires 16 and 18 are missing; 52 extant
  bifolia (50 complete + 2 half bifolia).
- Yale IIIF manifest (shared manifest.json): folio labels and canvas/image ids.
- Transcriptions (shared, read-only): ZL3b-n.txt (EVA, primary), IT2a-n.txt (EVA-T),
  GC2a-n.txt (v101).
- Study 149 numeric tables: src/study149_points.csv, src/study149_resultats_pairs.csv,
  src/study149_resultats_controls.csv, src/study149_resultats_sensitivity.csv.

## 3. Part A - Contact model for the numbering event

Method (pre-registered): a quire is a vertical stack of layers. A bifolium (i, j) is
folded (i above j, or j above i) or open flat (inner side up or outer side up). A page
pair is in contact when one page is the bottom surface of a layer and the other the top
surface of the next layer at the same lateral position. Arrangement families are
enumerated exhaustively (src/stacking_model.py, results in data/stacking_results.json).

Results for an 8-leaf quire (quire 3, folios 17-24; quire 1 is identical):

| family | arrangements | P(24v-23v contact) | P(8v-7v contact) |
|---|---:|---:|---:|
| BOOK (nested; closed front-up, closed back-up, open at all 9 openings) | 11 | 0 | 0 |
| CLOSED_PILE (all 4! orders x 2^4 fold orientations) | 384 | 0.125 (48) | 0.125 (48) |
| OPEN_PILE (all orders x 2^4 open orientations) | 384 | 0.125 (48) | 0.125 (48) |
| MIXED (one open sheet at each depth, rest folded) | 3072 | 0.09375 (288) | - |
| cross-quire decoy 32v-23v (stacked quires) | - | 0.015625 (1/64) | - |

Findings:

1. In every book-like arrangement (11 arrangements, including an open book at every
   spread), f24v never touches f23v and f8v never touches f7v. In a closed nested quire,
   f24v is an exterior page; its only possible page partner is f25r of the next quire.
2. Contact between 24v and 23v requires a pile-like stacking (loose bifolia, or an
   opened/flipped quire): it occurs in 1/8 of closed piles, 1/8 of open piles, and about
   9% of mixed piles.
3. Quires 1 and 3 have the same size, so the model probabilities for 8v-7v and 24v-23v
   are identical (verified exactly: 48/384 in both). The model cannot discriminate the
   two observations; only the pixel evidence can (3.61 px vs 10.0 px).
4. A single-moment constraint: a page can never be both writable (topmost at its
   position) and in contact with another page. Enumeration confirms 0 such arrangements
   (24v is topmost in 48/384 = 1/8 of closed piles). The 24v-23v junction therefore
   cannot be a pen stroke continuing directly from a page being written; it witnesses a
   stacking step after the number was written (ink offset), or an irregular leaf edge.
5. Partner distribution of 24v in a closed pile: 23v, 22v, 21v at 1/8 each; 18r, 19r,
   20r, 18v, 19v, 20v at 1/16 each (the distribution of 8v is identical with 7v, 6v, 5v
   at 1/8). If the 24v-23v trace is real, the same evidence process should be looked for
   on 22v and 21v at the bottom corner before concluding.

## 4. Part B - Fold-crossing catalog and text-side symmetry

### B1 Catalog

Fold pairs of bifolium (i, j): F1 = (i.v, j.r), the spread seen when opening at the
bifolium (inner side up); F2 = (i.r, j.v), the outer side.

The five illustration crossings claimed in the paper's text: 78v|81r (two streams,
fig. 1), 10v|15r (splashed stain), 33v|40r (blue petals), 58v|65r (green leaf), 76v|83r
(nymph's right arm). All five are conjoint per the collation, and all five are F1
(data/fold_symmetry_results.json, B1_claimed). Under an equiprobable fold-side null,
5/5 gives an exact two-sided binomial p = 0.0625. This is a pattern consistent with all
reported crossings being on the inner side of the fold, not a proof; the examples were
selected because crossings were visible, and F1 is the side seen when a book is opened,
so a selection bias toward F1 is plausible.

### B2 Symmetry tests (pre-registered)

Rationale: if a sheet was ruled and worked as one unit, the two halves should have more
similar line counts and column widths than unrelated pages. Statistics per fold pair:
dLines = |lines(a) - lines(b)|, dLen = |mean line length|. Controls: every non-conjoint
pair of text pages within the same quire. One-sided permutation test, 20,000 draws.

| transcription | stat | fold mean | control mean | diff | p (one-sided) | n fold/ctrl | MDE 80% |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b (EVA) | dLines | 9.54 | 8.05 | -1.49 | 0.900 | 98/1285 | 2.82 |
| ZL3b (EVA) | dLen | 7.95 | 8.94 | 0.98 | 0.157 | 98/1285 | 2.42 |
| IT2a (EVA-T) | dLines | 9.14 | 7.40 | -1.74 | 0.949 | 97/1263 | 2.54 |
| IT2a (EVA-T) | dLen | 7.63 | 8.42 | 0.79 | 0.177 | 97/1263 | 2.14 |
| GC2a (v101) | dLines | 9.10 | 7.41 | -1.70 | 0.948 | 97/1263 | 2.54 |
| GC2a (v101) | dLen | 4.88 | 4.75 | -0.13 | 0.615 | 97/1263 | 1.27 |

Sensitivity (ZL, excluding the foldout quires 14, 15, 17, 19): dLines diff -1.91,
p = 0.944; dLen diff 1.44, p = 0.044. Under the pre-registered rule this is at most a
"weak" line-length hint: the effect (1.44 chars) is below the pre-registered 2.2-char
threshold, it is one nominal p among eight tests, and it does not replicate in the main
ZL/IT/GC runs (p >= 0.16).

Conclusion: no evidence that conjoint halves behave as one ruled/written unit. The
line-count differences are, if anything, larger for fold pairs - a direction opposite to
the hypothesis, explained by illustration-heavy pages sharing a sheet (one half can be a
full-page drawing). The tests were powered for shifts of about 2.2-2.8 lines/characters
and cannot exclude smaller effects.

Descriptive line counts of the five claimed pairs (ZL): 10v 7 / 15r 15; 33v 11 / 40r 11;
58v 39 / 65r 1; 76v 41 / 83r 55; 78v 32 / 81r 31 (data/fold_pairs_ZL.csv).

### B3 A test that cannot be built from text

Paragraph continuation across a fold cannot be measured from the transcription:
IVTFF continuation markers (+) refer to the reading-order predecessor, not to the fold
partner. Nothing in a text-only corpus records which page was written next.

## 5. Part C - Audit of study 149 numbers (text tables only)

- C1 Reproduction: all 18 rows of pairs.csv reproduce from points.csv with the
  documented translation-only model (max absolute difference 4.9e-5 px). The arithmetic
  of study 149 is faithful to its points.
- C1b Reproduction of sensitivity.csv: all 18 rows reproduced exactly by moving one
  point at a time by at most the stated limit (2 px on Y, 3 px on D).
- Margins: Y series 24v-23v = 3.606 px against a 6 px threshold (margin 2.394); f8v-f7v
  fails by 4.0; the 32v-23v decoy fails by only 1.616 (7.616 px), specificity ratio 2.11;
  at a 9 px threshold the decoy would pass. D series (2004 photographs): 5.831 px
  against a 9 px threshold (margin 3.169). The Y-series 24v-23v sensitivity range under
  +/-2 px point moves is 1.0-6.4 px, so the conclusion depends on few pixels.
- C2/C3 as pre-registered are NOT APPLICABLE: a junction has only two point
  correspondences (left pair, right pair), so a leave-one-out fit is exactly determined
  (zero residual by construction) and a rotation+translation fit with four parameters
  fits four equations exactly. This was discovered at execution; no substitute was
  invented after seeing the data. The published +/-2 px sensitivity range remains the
  only available robustness measure.

## 6. Image data required for the visual follow-up

This run is text-only. The following exact data would settle the image questions.

Drawing-crossing (Part B), for each of the five pairs (a.v, b.r) - 78v|81r, 10v|15r,
33v|40r, 58v|65r, 76v|83r - and for controls:

- Full-resolution JPEGs from Yale IIIF, not rescaled previews:
  https://collections.library.yale.edu/iiif/2/<canvas>/full/max/0/default.jpg with canvas
  ids from the manifest: 78v 1006215, 81r 1006220, 10v 1006095, 15r 1006102, 33v 1006139,
  40r 1006152, 58v 1006189, 65r 1006190, 76v 1006211, 83r 1006224.
- Region: for a.v the right-edge strip (fold side), for b.r the left-edge strip; at least
  300 px wide at native resolution, over the full height of the drawing.
- Controls: (i) the F2 side of the same sheet (a.r, b.v); (ii) a non-conjoint decoy pair
  from the same quire at the same edge geometry; (iii) a known non-crossing pair.
- Protocol: two independent annotators mark stroke endpoints at the edge, direction and
  thickness, blind to which pair is conjoint; a translation-only alignment is fitted on
  the left-most unambiguous endpoint, and the error at the other endpoint is the
  prediction (same logic as study 149). Direction agreement within 20 degrees required.

Edge-mark stacking (Part A): the bottom-margin corner of f25r (canvas id needed from the
manifest) against f24v, and the bottom corners of f22v and f21v against f24v. A trace on
f25r would support numbering on closed stacked quires; a trace on f22v or f21v would
support pile-like stacking; a trace on 23v alone would be a single realization of a 1/8
model probability and should not be over-interpreted.

## 7. What is established, and what is not

- Established (model-level, exact): book arrangements cannot produce 24v-23v or 8v-7v
  contact; pile arrangements can, with probability 1/8, identically for both.
- Established (numeric): study 149's tables are internally reproducible; its 24v-23v
  result is a 2.1x specificity margin above the closest decoy, sensitive at the few-pixel
  level.
- Not established: that the 24v-23v junction is real ink transfer; that any drawing
  crosses a fold (unverified here, the paper's claims are catalogued, not checked);
  any conclusion about the original binding.

## 8. Limitations

- No visual inspection: the image claims of the paper and the ink junctions could not be
  verified by this run.
- Contact model: assumes all bifolia are aligned and complete; does not model parchment
  irregularity, through-leaf seepage, or pressure through several leaves.
- Symmetry tests are proxies: line counts confound ruling with illustration space, and
  text transcriptions cannot see drawings at all.
- The claimed F1 pattern has a plausible selection bias.

## 9. Next test

Annotate the five F1 strips and their controls as specified in section 6, and look for a
trace on f25r, f22v and f21v before accepting the 24v-23v junction as a stacking witness.

## Files

- PRE-REGISTRATION.md - plan and thresholds, written before the tests
- src/stacking_model.py - contact model; data/stacking_results.json
- src/fold_symmetry.py - fold catalog and symmetry tests; data/fold_symmetry_results.json,
  data/fold_pairs_ZL.csv
- src/repro149.py - audit of study 149; data/repro149_results.json
- src/study149_*.csv - fetched numeric tables
- src/singulion_openedition.html - collation source
