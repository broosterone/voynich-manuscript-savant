# Q21 retry - the eight repeated weights and the Voynich zodiac notices

Workstream Q21 retry, folder `wave17/q21-retry/`. Protocol frozen in [PRE-REGISTRATION.md](PRE-REGISTRATION.md) before any test was run.

## 1. Question and scope

Q21 in `docs/PISTES.md` of `alxbouchard/voynich-research` (after study 142): the eight repeated weights of one preparation give a controllable constraint; the `qoka` beginnings do not let one read a single weight; another explicit link in the same manual could guide the comparison between the notices of the zodiac signs.

Study 142 (`research/2026-12-15-poudres-et-mesures`) tested only the recipe section f103r-f116v (261 paragraphs, 23 folios). Its pair-pattern test found zero strict paragraphs in IT and ZL, and its nested-stroke excess (13 paragraphs) collapsed under a post-hoc control that kept both word edges (median 14; 444/499 IT, 420/499 ZL). The zodiac pages were never tested. This retry does only that, text-only.

## 2. Inputs and prior facts

- Shared read-only transcriptions: `ZL3b-n.txt`, `IT2a-n.txt`, `GC2a-n.txt`.
- Zodiac pages: the 12 pages with `$I=Z` (f70v2, f70v1, f71r, f71v, f72r1, f72r2, f72r3, f72v3, f72v2, f72v1, f73r, f73v), per edition.
- Study 142 documents copied into [data/](data/): RAPPORT.md, PROTOCOLE.md, METHODS.md, DIAGNOSTIC.md, poids.csv, RESULTATS.csv, paragraphes.csv, PISTES.md.
- [poids.csv](data/poids.csv): copy P = `iij iij j j j ij j j`, copy H = `iij iij j j j j j ij`. Both multisets are {j x5, iij x2, ij x1}: the only shared constraint is the 5/2/1 profile in any order; the copies differ only in the line of the single `ij` (line 3 in P, line 4 in H after alignment on the first unit line).

## 3. Tests (pre-registered)

- Strict group reading: field `^[a-z]+$`, not adjacent to a comma (uncertain spacing). See PRE-REGISTRATION.md section "Reading conventions".
- **H1 (pair pattern, exact necessary condition of study 142)**: on a page, eight disjoint adjacent (amount, U) pairs with three distinct amounts at counts >= 5, 2, 1; any order, gaps allowed, amount may equal U.
- **H2 (nested stroke pattern)**: in the page's continuous stream, R of length >= 4 with 5 disjoint R, 1 XR and 2 XXR for one nonempty X, counting every contiguous X before R. R is searched at exactly 4 characters (a longer R has a witness at 4 by dropping its right excess, as in study 142); X length is bounded at 12 (implementation limit).
- **H3 (can a weight be read)**: exact groups `lot`, `jlot`, `ijlot`, `iijlot`, groups ending in `lot`, and adjacent amount+unit pairs.

## 4. Results

Summary of [data/h1h2_zodiac.csv](data/h1h2_zodiac.csv), 12 pages x 3 editions:

| Test | ZL3b | IT2a | GC2a |
|---|---:|---:|---:|
| H1 pages with a hit | 0/12 | 0/12 | 0/12 |
| H2 pages with a hit | 0/12 | 0/12 | 0/12 |

**H1 is not merely negative, it is non-instantiable.** The most frequent strict group of a page is at most 7 in IT (f70v2, `ar`), 6 (f72r1, `aiin`), 5 (f72r3 `aiin`, f73r `ar`), and at most 4 in ZL and GC. Under the looser plain reading the maximum is still 7 (IT f70v2, GC f70v2). No unit reaches eight occurrences on any zodiac page, so the eight-dose constraint cannot even be formed there. [data/h3.json](data/h3.json)

**H2 is a genuine negative, not a vacuous one.** Each page had 10-17 candidate X strokes, so solutions were possible. Real text: 0 hits on all 36 pages. Shuffled text (499 within-line shuffles per page, [data/shuffles_zodiac.csv](data/shuffles_zodiac.csv)): 216/5988 hits in ZL (max 133/499 on f72v3, 26.7%), 131/5988 in IT (max 50/499 on f73r), 0 in GC. The real zodiac text thus sits at the bottom of the shuffle distribution everywhere; the nested indicator is satisfied by shuffled text far more often than by the manuscript's zodiac notices. As in study 142's diagnostic, this indicator is ambiguous rather than probative.

**H3**: `lot` does not occur anywhere in ZL, IT or GC - neither as a whole group, nor as the ending of any group (verified by independent grep). No amount+unit pair exists, so no weight can be read from a manual link.

## 5. Controls and calibration

[data/controls.json](data/controls.json):

| Control | Result | Pre-registered requirement |
|---|---|---|
| Injection of the 8-dose signature, H1 | 100/100 detected | 100/100 |
| Injection, H2 | 100/100 detected | 100/100 |
| Decoys without injection, H1 | 0/100 | <= 5/100 |
| Decoys, H2 | 1/100 | <= 5/100 |
| Recoded signature, true (X, R) among solutions, groups kept | 100/100 | 100/100 |
| Recoded signature, any solution, continuous | 100/100 (inclusion only) | reported |

Two further checks:
- **Replication of study 142**: the H1 search on their 261 recipe paragraphs returns 0 hits in IT and 0 in ZL, exactly their strict result ([data/replication_142.csv](data/replication_142.csv)). This validates the implementation against theirs.
- **Exactness of the searches**: `src/verify.py` compares both DPs with brute-force enumeration on 600 random small cases (300 pair, 300 nested): 0 mismatches.

Implementation notes, reported honestly: the first injection control failed because my harness inserted the eight doses non-adjacently; it was fixed and rerun before any conclusion was drawn from the real data. GC2a is dominated by uncertain fields (13-43 strict fields per page), so it is weak evidence; its zeros are consistent with the other two editions.

## 6. Documentary check - explicit manual links

From the KdiH records cited by study 142 (notes in [data/manual_catalogue_notes.md](data/manual_catalogue_notes.md)): the powder recipe is transmitted in parallel in KdiH 87.1.1 (Cpg 291), 87.1.10, 87.1.11 (LJS 463) and 87.1.18. LJS 463 contains zodiac-sign medallions, a zodiac chapter, planets and a zodiac man; Cpg 291 has planets and a zodiac man but the calendar's zodiac-sign depictions are missing. The explicit link documented in the catalogue is recipe-to-recipe (parallel copies), not recipe-to-zodiac. No textual link between the powder preparation and a zodiac notice is attested.

## 7. Interpretation

- The eight repeated weights give only the 5/2/1 profile, and the zodiac notices cannot host it: no group reaches eight occurrences (H1 impossible on all 36 page-edition cells).
- The nested pattern is absent from all zodiac pages while shuffles produce it often (H2, up to 26.7% on one page): no signal, and the indicator is weak by nature.
- The manual's unit form `lot` has no counterpart anywhere in the EVA text, and no explicit recipe-zodiac link exists in the text-only record (H3).
- The stop rule of the pre-registration is triggered: the text-only part of Q21 is answered negatively. A restart would need numerals (or doses) actually written on the zodiac notices (image work), an independent anchor for the unit, or an explicit rubric in the manuals' scans tying a recipe to a zodiac sign.

## 8. Files

- `PRE-REGISTRATION.md` - frozen protocol.
- `src/q21.py` - parser, H1/H2/H3, controls, shuffles, replication.
- `src/verify.py` - brute-force exactness checks.
- `data/` - study 142 documents, `poids.csv`, the study 141 METHODS (261-paragraph parser), and result files `h1h2_zodiac.csv`, `h3.json`, `controls.json`, `shuffles_zodiac.csv`, `replication_142.csv`, `manual_catalogue_notes.md`.

## Résumé (français)

Reprise ciblée de Q21. La contrainte des huit poids répétés n'est que le profil 5/2/1, et elle n'est pas instanciable sur les notices du zodiaque : aucun groupe n'y atteint huit occurrences (maximum 7, IT f70v2). Le motif imbriqué (R, XR, XXR) n'apparaît sur aucune des douze pages dans les trois transcriptions, alors que des textes mélangés le satisfont souvent (jusqu'à 133/499 sur une page). L'unité `lot` du manuel est absente de tout le texte EVA, et les catalogues n'attestent qu'un lien recette-recette entre copies, pas un lien recette-zodiaque. La partie textuelle de Q21 est close négativement.
