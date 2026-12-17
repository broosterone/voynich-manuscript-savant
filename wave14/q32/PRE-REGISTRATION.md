# Pre-registration - Q32 (study S131: glyph spotting without EVA)

Date: 2026-12-16. Written before any aggregate result of this workstream was computed.

## Question (Q32)

"S131: glyph spotting without EVA needs a true control for absence of duplicates and an independent annotation of boundaries."
Source of the question: docs/PISTES.md ("Apres l'etude 131") in alxbouchard/voynich-research, pointing to research/2026-12-15-encre-seule/RAPPORT.md.

The source study presents an ink-only recurrence detector tested on 179 manuscript views plus Omniglot synthetic control pages. Its own methods note (decision rule 3) that "The detector can choose a false match even on a page with no repeat... A page-level absence detector would need separate validation", and (inputs) that the reference map "uses ZL... The two transcriptions and the map do not constitute three independent validations."

## Data

Read-only, in tmp/voynich-2026-12-16/:
- ZL3b-n.txt (EVA-, Zandbergen-Landini), IT2a-n.txt (EVA-T, Takahashi), GC2a-n.txt (v101, Currier/GC).
- manifest.json (Yale IIIF, 213 canvases).

Fetched read-only from alxbouchard/voynich-research (main):
- research/2026-12-15-encre-seule/inventory.csv (204 rows: 179 transfer, 1 pilot, 1 pilot-back, 11 wide, 12 not-cached; oid, page, dimensions, sha256, IIIF url)
- resultats/cases.csv (180 rows: per-view first proposal and outcome), resultats/calibration.csv (60 rows: Omniglot control), resultats/transfer.json, resultats/predictions.jsonl, resultats/alignment.csv, resultats/unmapped.csv, RESULTATS.csv
- docs/PISTES.md, RAPPORT.md, METHODS.md, PROTOCOLE.md.

No file outside wave14/q32/ is modified. Network use is read-only.

## Token definitions (text side)

Parser: copied IVTFF 2.0 subset parser of wave1/b1-corpus (unchanged in src/ivtff.py).
- Primary reading only (first option of [...]); '?' tokens and tokens starting with '@' are excluded from identity matching.
- Eligible token: length >= 3 characters (after exclusion), no '?'.
- Exact pair: two distinct occurrences of the identical token string.
- Near pair: two distinct occurrences with equal length >= 3 and Levenshtein distance exactly 1.
- Line-level pair: both occurrences on the same numbered locus line. Page-level pair: anywhere on the same page.
- ZL and IT are compared lowercased; GC is parsed without lowercasing (v101 is case-sensitive).

## Pre-registered tests

### A. Replication of the published Omniglot control (calibration.csv)
A1. For condition=unique (20 alphabets), count outcomes 'exact' vs 'different' separately for the shape rule ('prediction') and the geometry rule. Expected per RAPPORT: both rules propose a (false) pair on 20/20 pages. Report the exact counts; any deviation from the RAPPORT text is reported as a discrepancy.
A2. For conditions new_trace and same_trace, count 'exact' for both rules. Expected per RAPPORT: shape 19/20 and 20/20; geometry 2/20 and 18/20.

### B. Absence-control audit on the 179 transfer views (cases.csv + inventory.csv)
B1. Stratify the 179 views by reference_pairs == 0 vs >= 1. Cross-check that the >= 1 count equals reference_possible = 129 from transfer.json; report any difference.
B2. In the reference_pairs == 0 stratum, tabulate the 'pair' outcome (exact / different / uncertain_or_short / location / unmapped) and the same for the 'geometry' rule. Any 'exact' in this stratum contradicts the reference_pairs definition and is reported as an inconsistency, not silently dropped.
B3. Absence separability: compute the AUC (Mann-Whitney, ties counted 1/2) of 'score' and of 'similarity' for reference_pairs == 0 versus >= 1, over the 179 views. Pre-registered interpretation bands: AUC < 0.60 no discrimination; 0.60-0.70 weak; 0.70-0.85 moderate; > 0.85 strong. No threshold is used to declare success; the bands are descriptive.
B4. Shape-score discrimination among adjudicated proposals: AUC of 'similarity' and 'score' for pair outcome exact versus different (all other outcomes excluded). Same bands.

### C. Transcription-side duplicate reference (shared data)
For each of the 179 transfer pages (matched by page name):
C1. Counts: views with >= 1 line-level exact pair in ZL; in IT; in both; views with >= 1 page-level exact pair in both; the same for near pairs. Report all counts.
C2. Compare with reference_possible = 129. Pre-registered statement to evaluate: if the page-level exact count in both editions is far below 129, the map/registry contributes duplicates the editions do not contain; if far above, the strict reference criteria exclude many genuine transcription duplicates. Report both comparisons (line-level and page-level) and the direction.
C3. Text-pure absence set: views with zero exact and zero near pairs at page level in both ZL and IT. Count it, and cross-tabulate with the cases.csv pair outcome (B2). Pre-registered: this set is the only subset of views where a shape detector's proposal would be a guaranteed false positive under any reasonable shape theory; report its size honestly.
C4. Report unmatched page names between inventory and transcriptions; excluded from C1.

### D. Boundary-annotation independence (shared data)
D1. For each locus line present in both ZL and IT: concatenate tokens without spaces. If the two character streams are exactly equal (self-validating pairing), compare the sets of boundary positions (indices between characters). Classify: identical boundary set; same characters but different boundary set. Report counts and fractions over paired lines with >= 2 tokens.
D2. On those char-identical lines: mean Jaccard distance of boundary sets, number of lines with at least one merge (k ZL tokens -> 1 IT token) and at least one split, and the total number of tokens involved in a merge/split.
D3. GC is a different alphabet: only token counts per line are compared (mean tokens per line and per page, ratio GC/ZL and GC/IT on shared loci). No character-level comparison is claimed.
D4. Pre-registered decision rule: if >= 5% of char-identical paired lines have a different boundary set, then ZL, IT and the ZL-derived map cannot be treated as independent boundary annotations, and a manual image-based annotation is required for Q32.

### E. Image data requirements (documentation only)
E1. From inventory.csv: number of transfer images, their pixel dimensions, and the IIIF service form. Verify one IIIF request returns a JPEG (read-only, infrastructure check; no image-based research result is claimed in this workstream).
E2. Enumerate exactly the image data a full execution of Q32 would need (see REPORT.md), and state which of the two Q32 requirements (absence control / boundary annotation) each item serves.

## Reporting rules
- Every negative or null outcome is reported with its numbers.
- No test above is dropped after seeing its result.
- The pre-registered bands (B3, B4, D4) are descriptive; no post-hoc threshold is introduced.
