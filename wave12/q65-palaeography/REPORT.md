# Q65 - Independent palaeography of the discriminating loci

Workstream Q65 of the Voynich assault. Folder: wave12/q65-palaeography/.
Date: 2026-12-16. Everything below was pre-registered in PRE-REGISTRATION.md
before the locus-level statistics were computed.

## French abstract

**Question.** Q65 (docs/PISTES.md, « Autres pistes non épuisées ») : paléographie
indépendante des loci discriminants, sans fournir à l'évaluateur le mot souhaité.
**Données.** Transcriptions ZL (EVA), IT (EVA-T) et GC (v101), une seule main
d'œuvre. **Méthode.** Alignement mot à mot des lignes appariées, puis alignement
des signes ; inventaire v101 ; tests de registre ; pré-enregistrement et contrôles.
**Résultats.** Sur 4 572 lignes appariées, 34 129 paires de mots s'alignent :
89,9 % identiques, 10,1 % différentes ; 5 964 loci (17,5 %) sont discriminants.
Six signes (o, a, e, r, s, ch) couvrent 80 % des substitutions, et les alternatives
du transcripteur ZL retrouvent les mêmes couples (o:a, s:r, y:o, ch:ee, g:m, t:k).
v101 emploie 76 symboles pour 31 glyphes EVA (médiane 3 variantes par glyphe,
15 pour e), avec une correspondance cohérente à 95,5 % contre 32,9 % pour un
appariement mélangé. En revanche, la différence de registre A/B (1,88 point,
p = 0,0001) reste sous le seuil pré-enregistré de 2 points, et le classement par
risque ne concentre pas les événements (87,7 % des loci nécessaires pour 95 %).
**Limite.** Aucune image n'a été examinée : les coordonnées locus-pixel manquent.
**Prochain test.** Pilote aveugle sur 100 loci (a/o, r/s) avec deux paléographes,
fiches sans le mot attendu, score de Fisher ; services IIIF documentés par folio.

## Question and source

Q65 appears in wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md (section A,
"Autres pistes") and comes from the Codex repository alxbouchard/voynich-research,
file docs/PISTES.md, "Autres pistes non épuisées", dated 2026-12-16:

> Paléographie indépendante des loci discriminants, sans fournir à l'évaluateur
> le mot souhaité.

The repository README adds that the notebook "reste à confronter à une expertise
paléographique et à une évaluation indépendantes". The repo state is open; our
status for Q65 was "not addressed". The lead has no dedicated study or data file
in the Codex repository: it is a methodological requirement, so this workstream
interprets it as three sub-tasks:

1. identify the discriminating loci from the text record (where sign identity
   or word boundary is not settled by the transcription);
2. quantify the letterform information that EVA collapses, and the scribe or
   register proxies available from the text;
3. specify a blind palaeographic protocol in which the evaluator never sees
   the wanted word.

Actual palaeography of the letterforms is outside the reach of this workstream:
there are no locus-to-pixel coordinates, no crops, and no human expert.

## Data

Shared read-only files in tmp/voynich-2026-12-16/:

- ZL3b-n.txt - ZL 3b, EVA, 2025-05-13: 227 pages, 4,598 text lines.
- IT2a-n.txt - EVA-T, 2025-06-25: 225 pages, 5,215 text lines.
- GC2a-n.txt - v101 (Glen Claston alphabet), 2025-06-25: 226 pages, 5,593 text lines.
- manifest.json - Yale IIIF Presentation 3 manifest, used only to map folios to
  image-service ids for the future protocol.

No image was downloaded or inspected. No file outside this folder was modified.

## Method

Full rules are in PRE-REGISTRATION.md; summary:

- Parse IVTFF lines, keeping markup events (alternative [a:b], uncertain {…},
  unknown ?, uncertain space ",", gap <->) attached to their tokens.
- Compare ZL and IT line by line on the 4,572 lines with the same page and line
  number (211 of the 213 ZL text pages). There are 26 unmatched ZL lines and 643
  unmatched IT lines; most of the latter are foldout panels recorded under
  different page names (e.g. f72r2 in IT vs f72r1 in ZL), plus f116v/fRos, and a
  few pages where IT records many more lines than ZL (f99r: 52 vs 18).
- Align token sequences per line with Needleman-Wunsch (identical = 1,
  otherwise 0.5 x string similarity, gap -0.4), then align EVA glyphs inside
  unequal pairs (greedy longest match over cth, ckh, cph, cfh, ch, sh).
- Candidate discriminating locus: an aligned token pair that is unequal, or
  that carries a markup event in either transcription.
- Register proxy: Currier language A/B from the ZL page headers (a grouping
  variable only, never used to select loci).
- Controls and thresholds were fixed in advance (see Results).

## Results

### 1. Cross-transcription loci

| Quantity | Value |
|---|---:|
| Matched lines | 4,572 |
| Aligned token pairs | 34,129 |
| Identical | 30,679 (89.9 %) |
| Different | 3,450 (10.1 %) |
| Unpaired tokens (one side only) | 1,736 |
| Candidate discriminating loci | 5,964 (17.5 %) |
| - unequal pairs | 3,450 |
| - ambiguous but identical pairs | 2,514 |

Markup census: ZL has 671 alternatives, 357 uncertain readings, 94 unknown
signs, 2,473 uncertain spaces (comma) and 750 gaps; IT has 148 unknown signs
and 785 gaps and no alternative/uncertain/comma markup. A direct count of the
ZL constructs gives 676 [a:b] alternatives of 165 distinct types (the token
pipeline records 671; the two counts differ by five and are reported as-is).

The 5,964 candidates are the operational size of the palaeographic workload
if every discriminating locus were examined. It is a lower bound: the 1,736
unpaired tokens are excluded by the pre-registered candidate rule. The pages
with most candidates are f75r (93), f111r (90), f111v (79), f76r (78) and
f86v6 (78).

### 2. Where the letterforms disagree

The 3,450 unequal pairs contain 5,901 glyph operations: 1,881 substitutions,
2,207 insertions and 1,813 deletions, i.e. 1.71 operations per unequal pair.
The substitutions form 132 distinct unordered glyph pairs. The 7 most frequent
pairs cover 61.6 % of all substitutions:

| Pair | Count | Share | Cumulative | Example (ZL/IT) |
|---|---:|---:|---:|---|
| a/o | 490 | 26.1 % | 26.1 % | f100r.15.6 dareu/dorean |
| r/s | 235 | 12.5 % | 38.5 % | f101r.4.16 dairin/daisin |
| ch/e | 128 | 6.8 % | 45.4 % | f100r.14.9 ykeeeo/ykecho |
| k/t | 100 | 5.3 % | 50.7 % | f101r.3.3 qokol/qotol |
| o/y | 86 | 4.6 % | 55.2 % | f101r.3.4 shey/sheo |
| ch/sh | 61 | 3.2 % | 58.5 % | f100r.13.7 deeomchol/deeamshol |
| e/o | 58 | 3.1 % | 61.6 % | f102r2.17.9 choky/cheky |

H1 (concentration) is supported: six glyphs - o, a, e, r, s, ch - cover 80 %
of the substitution events (pre-registered threshold <= 10), and the ranking
is stable across halves (Spearman rho = 0.971, p = 5.7e-19, 30 glyphs).

The ZL transcriber's own alternatives, which are independent of the ZL/IT
comparison, name nearly the same contrasts: o:a 95, s:r 57, a:o 52, r:s 36,
o:y 23, y:o 19, ch:ee 14, g:m 14, a:y 12, ee:ch 11, t:k 9. The uncertain
readings are dominated by gallows groups: ikh 32, cthh 26, ith 24, ckhh 24,
ch' 22, ck 21, ct 17 (397 constructs, 104 types).

### 3. v101: how much letterform detail EVA collapses

GC (v101) uses 76 distinct symbols (158,629 instances, entropy 4.156 bits,
top-20 share 95.3 %, no singletons) against 31 EVA glyphs on the same lines
(157,073 instances, entropy 3.881 bits). The alphabet ratio is 2.45.

H3 was stated as two clauses: more symbol types, and more symbols per token.
The first holds; the second does not. v101 has 3.891 symbols per token against
4.458 EVA glyphs per token (ratio 0.873): it distinguishes more variant forms
but merges some EVA composites (e.g. ch as one symbol).

An exploratory mapping (index-paired words in equal-count lines, 76,381 mapped
symbol pairs) is strongly interpretable: for the 50 v101 symbols with at least
20 observations, the weighted share of pairs going to one majority EVA glyph is
95.5 %, against 32.9 % for a page-shuffled pairing. The median EVA glyph is
written with 3 distinct v101 symbols (>= 5 % share each); the maximum is e with
15, then r, s, sh with 8, h 7, m 6. This is the best textual estimate of how
much allographic detail EVA merges - but it cannot separate a true allograph
from a transcription error or a different segmentation convention.

### 4. Register proxies

Currier A pages: 114 pages, 10,954 aligned tokens, 10.99 % disagreement.
Currier B pages: 81 pages, 22,243 tokens, 9.11 %. Difference 1.88 points,
two-sided permutation p = 0.0001 (10,000 label shuffles).

H2 is not supported: the pre-registered rule required p <= 0.01 and an
absolute difference >= 2 points. The difference is statistically detectable
but smaller than the pre-registered effect-size bar. It is also confounded:
A pages are much shorter (about 96 tokens per page on average vs 275 for B),
and Currier language tracks section and hand.

### 5. Ranking and controls

H4 (risk ranking) is not supported. Learning per-glyph substitution rates on
one half of the pages and ranking candidate loci on the other half needs
2,490 of 2,840 candidates (87.7 %) to cover 95 % of events in one direction,
and 2,739 of 3,124 (87.7 %) in the other - well above the 50 % threshold. A
simple risk score does not concentrate the palaeographic work usefully.

| Control | Observed | Null / threshold | Outcome |
|---|---|---|---|
| Line-shuffled null (200 shuffles) | 30,679 identical tokens | null mean 365.0, max 423, p99 404 | passes (far above p99) |
| Split-half rank stability | rho 0.971 | >= 0.5 | passes |
| Positive injection (200 one-glyph edits) | 200/200 recovered | >= 90 % | passes (pipeline valid) |
| Register permutation | 1.88 points, p = 0.0001 | p <= 0.01 and >= 2 points | fails on effect size |
| v101 mapping vs shuffled | 95.5 % vs 32.9 % | shuffled clearly lower | passes |

Summary of decision rules: H1 supported; H2 not supported (small effect);
H3 half supported (more types, fewer symbols per token); H4 not supported.

## What requires the actual images

Nothing above examined a letterform. The image-based part needs:

1. **Locus-to-pixel coordinates.** The transcriptions give only folio, line and
   token index. Needed: word- or sign-level bounding boxes per folio, from
   manual annotation or a layout model run on the IIIF images. This is the one
   missing item that blocks everything else.
2. **Images.** The Yale IIIF manifest covers all 213 canvases at full
   resolution (Image API 2, verified in wave1/d1-imaging). Service ids per
   folio are saved in data/iiif_services.csv; e.g. f100r is
   https://collections.library.yale.edu/iiif/2/1006248, its info.json is
   .../1006248/info.json, and a region crop is requested as
   .../1006248/x,y,w,h/full/0/default.jpg. Multispectral data exist for ten
   pages only (1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v).
3. **A blind sheet.** For each locus: a crop of the individual sign(s), not
   the whole word, plus a matched crop from a control locus whose hypothesised
   reading is different. Items are randomised and identified by an opaque id.
   No hypothesis word, transcription or line text appears on the sheet.
4. **The palaeographer's task.** Classify the letterform from a fixed
   descriptive vocabulary (closed/open loop, minim count, ascender, ligature,
   ...), give a confidence, and allow "indeterminate".
5. **Sealing and scoring.** Answers are sealed and hashed before the hypothesis
   key is opened; a third party scores them with a pre-specified test (Fisher
   exact on reading x classification) on two independent locus classes.
   A discrimination would need p <= 0.05 in both classes with the same
   direction.

## Limitations

- ZL and IT are two transcriptions of one manuscript, not independent
  observers with independent access to the images. 89.9 % is an
  inter-transcription agreement, not inter-annotator reliability; shared
  conventions can inflate it and individual errors can deflate it.
- The markup is asymmetric: IT carries no alternative, uncertain or comma
  events, so the ambiguity census is effectively ZL-only.
- Glyph alignment is a heuristic; transcribers segment composites differently
  (ch, sh, cth ...), which produces some apparent substitutions such as ch/e.
- The candidate set includes comma-driven boundary ambiguities; unpaired
  tokens are excluded, so 5,964 is a lower bound of the discriminating loci.
- The v101 mapping is exploratory and cannot separate allographs from
  transcription errors; v101's 76 symbols include punctuation glyph codes, and
  the inventory counts transcription categories, not physical letterforms.
- Currier A/B is confounded with section, hand and page length.
- No image was inspected and no palaeographer was involved: every statement
  about actual letterforms remains a statement about the transcription.

## Next test

1. **Blind pilot (images).** Take 100 loci from the two dominant pairs (a/o,
   r/s) on the top candidate pages (f100r, f75r, f111r; IIIF ids in
   data/iiif_services.csv), obtain bounding boxes, prepare single-sign crops
   with matched controls, and have two palaeographers classify them blind.
   Score with Fisher exact as above. This is the only way to answer Q65 as
   literally stated.
2. **Cheap textual follow-up (no images).** v101 distinguishes several symbols
   that map predominantly to a vs o, and to r vs s. If those v101 distinctions
   are consistent across pages, the palaeographic question is already partly
   encoded in the transcription and can be tested on held-out pages without
   any image - a pre-registered test of whether the finer alphabet resolves
   exactly the loci where EVA transcribers disagree.

## Files

- PRE-REGISTRATION.md - definitions, thresholds, controls, decision rules.
- src/ivtff_q65.py - IVTFF parser with markup events.
- src/align_q65.py - EVA glyph segmentation, token and glyph alignment.
- src/run_loci.py - main ZL/IT analysis (H1, H2, H4, split-half, injection).
- src/run_null.py - line-shuffled null (200 shuffles).
- src/run_gc.py - v101 inventory and exploratory mapping.
- src/run_ambiguity.py - ZL alternatives and uncertain readings.
- src/run_priority.py - confusion priority table and folio/IIIF map.
- data/ - loci_summary.json, substitutions.csv, locus_events.jsonl,
  priority_confusions.csv, ambiguity_summary.json, gc_inventory.json,
  register.json, split_half.json, h4_ranking.json, injection.json,
  null_lineshuffle.json, iiif_services.csv.
