# PRE-REGISTRATION - Q21 retry (zodiac notices and the eight repeated weights)

Date 2026-12-17. Folder `wave17/q21-retry/`. Prior work: `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (Q21) and the study 142 of `alxbouchard/voynich-research`, `research/2026-12-15-poudres-et-mesures/` (RAPPORT, PROTOCOLE, METHODS, DIAGNOSTIC, poids.csv). Written before running any test of this retry.

## Question

Q21 (PISTES.md): "Les huit poids repetes d'une preparation donnent une contrainte controlable. Les debuts `qoka` ne permettent pas d'en lire un seul. Un autre lien explicite dans le meme manuel peut guider la comparaison entre les notices des signes du zodiaque."

Three text-only parts are retried here:
(a) the eight repeated weights;
(b) the zodiac sign notices of the Voynich manuscript;
(c) explicit links in the manual.

## Facts taken from prior work (not re-tested here)

- `poids.csv`: copy P = `iij iij j j j ij j j`; copy H = `iij iij j j j j j ij`. Both multisets are {j x5, iij x2, ij x1}: five times one quantity, twice a second, once a third.
- Study 142 covered only f103r-f116v (261 paragraphs, 23 folios; `resultats/paragraphes.csv`). The zodiac pages were NOT covered.
- Study 142 found 0 strict pair-pattern paragraphs in IT and ZL; its nested-stroke test gave 13 paragraphs, but the post-hoc within-paragraph control preserving both word edges gave median 14 (444/499 IT, 420/499 ZL), so the indicator is ambiguous.
- No weight has been read; the `qoka` beginnings do not read one.

## Data

- Shared read-only transcriptions: `ZL3b-n.txt`, `IT2a-n.txt`, `GC2a-n.txt`.
- Zodiac pages: every page whose IVTFF header carries `$I=Z` (12 pages per edition: f70v2, f70v1, f71r, f71v, f72r1, f72r2, f72r3, f72v3, f72v2, f72v1, f73r, f73v). No other pages enter H1/H2/H3.
- Unit of analysis: page.

## Reading conventions (fixed now)

- Inline `<! ... >` comments removed; `<%>` and `<$>` markers removed.
- Fields split at `.`, `,` and whitespace.
- Strict field: `^[a-z]+$` and adjacent to no comma separator (commas mark uncertain spacing, as in study 142). Pair adjacency requires two strict fields.
- Continuous stream: valid fields (`^[a-z]+$`) concatenated, commas deleted, each invalid field replaced by one barrier `#`; line boundaries do not break the stream.
- EVA letters a-z only.

## H1 - pair pattern (exact necessary condition of study 142) on zodiac pages

For a page: exist U and 8 disjoint adjacent pairs (amount, U), with three distinct amount values having counts at least 5, 2, 1. Amounts may equal U; any order; arbitrary gaps; no position shared.

- Prediction registered from study 142: 0 pages in every edition.
- A positive counts only if it survives control C3 with one-sided p <= 0.01.

## H2 - nested stroke pattern (same shape as the R test of study 142) on zodiac pages

For a page's continuous stream: exist a nonempty X and R of length >= 4 with at least 5 disjoint R, 1 XR and 2 XXR, where every contiguous X immediately before a chosen R is counted (k = 0, 1 or 2 exactly).

- Statistic: number of pages reaching the threshold, per edition.
- Prediction: the recipe-section medians were 6.78 (IT) and 7.72 (ZL); with only 12 zodiac pages I predict no excess over shuffles. Any excess must survive C3 with one-sided p <= 0.01 to be a hit.

## H3 - can a weight be read (manual link)?

Exact group matches of the preparation in the Voynich text: `lot` as a whole group, `jlot`, `ijlot`, `iijlot` as whole groups, and `lot` as a final substring. "A weight can be read" requires at least one adjacent (amount in {j, ij, iij}) + `lot` pair in a zodiac notice, plus the H1 pattern with that U.

- Prediction: no adjacent amount+unit pair in the zodiac pages.

Documentary part (descriptive, not statistical): check the catalogue entries of LJS 463 and Cpg 291 (kdih.badw.de records cited by study 142) for an explicit link between the recipe and zodiac content.

## Controls

- C1 injection (must pass): 100 synthetic paragraphs built on a zodiac page's own line lengths and group inventory, with the 8-dose signature injected as separate fields. H1 and H2 must detect them 100/100.
- C2 decoys: 100 same paragraphs without injection. If more than 5 of 100 satisfy H1 or H2, a positive on real data is not interpretable.
- C3 shuffles: 499 within-line shuffles per page and edition, preserving line lengths, invalid slots and word frequencies; one-sided p = (1 + #{shuffles with a hit}) / 500.
- C4 calibration: 100 recodings of the historical signature with fresh random codes. With groups preserved, the injected (X, R) must be among the solutions 100/100. The continuous version is reported as inclusion, not uniqueness.

## Stop rule

If H1 = 0, H2 shows no page with p <= 0.01 and H3 finds no amount+unit pair, the text-only part of Q21 is answered negatively: no weight can be read from the zodiac notices under this necessary condition. Record it and stop on this lead. A restart needs numerals on the zodiac notices (image work) or an independent anchor for the unit.

## Files

`src/` (parser and tests), `data/` (inputs and result CSVs), `REPORT.md` (English body, short French abstract).
