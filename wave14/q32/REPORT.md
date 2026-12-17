# Q32 - A true absence control and an independent boundary annotation for EVA-free glyph spotting (study S131)

Workstream: Q32, wave14/q32. Date: 2026-12-16. Pre-registration: [PRE-REGISTRATION.md](PRE-REGISTRATION.md) (written before any aggregate result).

## Question

Q32 (from the Codex open-questions map): "S131: glyph spotting without EVA needs a true control for absence of duplicates and an independent annotation of boundaries."

In other words: study 131 finds repeated ink shapes without an alphabet, but (a) its control cannot show that the detector is silent on pages with no repetition, and (b) the words it matches are delimited by annotations that are not independent of each other. This workstream re-analyses the published study data and the shared transcriptions to measure how large both gaps are, and documents what image data a full execution would need.

## Source

- docs/PISTES.md, entry "Après l'étude 131" (alxbouchard/voynich-research).
- research/2026-12-15-encre-seule/: RAPPORT.md, METHODS.md, PROTOCOLE.md, inventory.csv, RESULTATS.csv, resultats/{cases,calibration,alignment,unmapped}.csv, transfer.json, predictions.jsonl.
- Shared transcriptions: ZL3b-n.txt (EVA-, Zandbergen-Landini), IT2a-n.txt (EVA-T, Takahashi), GC2a-n.txt (v101).

All fetched files are read-only copies under tmp/voynich-2026-12-16/codex-src/encre-seule/; nothing outside wave14/q32/ was modified.

## Data

| dataset | content | size used here |
|---|---|---|
| inventory.csv | IIIF images for the study | 179 transfer views + 1 pilot + 1 pilot-back + 11 wide + 12 not-cached |
| cases.csv | first proposal per view and its adjudication | 179 transfer rows |
| calibration.csv | Omniglot controls | 20 alphabets x 3 conditions |
| transfer.json | published summary | reference_possible = 129 |
| ZL / IT / GC | transcriptions | 227 / 225 / 226 pages |

The 179 transfer views are matched to the transcriptions by page name: 171 match; 8 are foldout-part names (f85r-part, f90r, f90v-part, f95v-part, f95v, f101v-part, f102v-part, f102v-part-2) that the editions split or name differently (e.g. f90r1/f90r2). They are reported and excluded from transcription-based counts.

Token definitions (fixed in the pre-registration): primary reading only; tokens containing "?" or starting "@" excluded; exact pair = two occurrences of the identical token (length >= 3); near pair = equal length >= 3 and Hamming/Levenshtein distance exactly 1.

## Method

All tests A-D were fixed in PRE-REGISTRATION.md before computation, and none was dropped:

- **A** replication of the published Omniglot control (calibration.csv).
- **B** absence-control audit on the 179 real views: stratify by reference_pairs = 0 vs >= 1, tabulate outcomes, and measure AUC of the detector score for absence vs presence, and exact vs different.
- **C** transcription-side duplicate reference: per view, exact/near pairs at line and page level in ZL and IT; cross-tabulated with the reference strata.
- **D** boundary independence: on locus lines where ZL and IT have exactly the same concatenated character stream (self-validating pairing), compare the sets of word-boundary positions (Jaccard distance, merges, splits); GC is compared by token counts only (different alphabet).
- **E** documentation of the image data a full execution needs, plus one read-only IIIF availability check.

## Results

### A. The Omniglot control replicates: no absence behaviour

| condition | shape rule | geometry rule |
|---|---|---|
| unique (no duplicate on the page) | 20/20 propose a pair, outcome "different" (all false) | 20/20 propose a pair, outcome "different" (all false) |
| new_trace | 19 exact, 1 different | 2 exact, 18 different |
| same_trace | 20 exact | 18 exact, 2 unmatched |

This matches the RAPPORT text ("les deux règles proposent une paire sur les 20 pages" when every group is unique). The detector has no abstention: on duplicate-free pages it always returns a top pair, and the pair is always wrong. A page-level absence decision is a separate, unvalidated problem (as METHODS itself states).

### B. On the real manuscript, the 50 "absence" views are not absence controls

Of 179 transfer views, 129 have at least one reference pair and 50 have none (matching reference_possible = 129; 538 reference pairs in total). First-proposal outcomes on the 50 no-reference-pair views:

| outcome | shape rule (pair) | geometry rule |
|---|---:|---:|
| exact | 0 | 0 |
| different | 7 | 5 |
| uncertain_or_short | 8 | 9 |
| location | 0 | 1 |
| unmapped | 35 | 35 |

So 35/50 proposals cannot be adjudicated at all, and of the 15 adjudicable ones 7 are confirmed false (47%). The full outcome table over 179 views is exact 24, different 37, uncertain_or_short 22, location 2, unmapped 94 - identical to the published table.

Detector confidence does not separate absence from presence: AUC = 0.698 for score and 0.673 for similarity (pre-registered bands: weak, < 0.70). Among adjudicated proposals the shape score separates exact from different only moderately: AUC = 0.740 (score) and 0.735 (similarity), n = 24 vs 37.

### C. Duplicates are ubiquitous: a "duplicate-free" reference view barely exists

Over the 171 matched views:

| measure | count |
|---|---:|
| >= 1 exact page-level pair in both ZL and IT | 168 |
| >= 1 near page-level pair in both ZL and IT | 170 |
| >= 1 exact line-level pair in both ZL and IT | 148 |
| reference_possible (map-based) | 129 |

The map-based reference declares a possible pair on 129 views, but plain token identity in both editions finds duplicates on 168 of 171. Cross-tabulation with the reference strata:

| reference stratum | matched views | exact pair (page) | near pair (page) | exact pair (line) | pure of any duplicate |
|---|---:|---:|---:|---:|---:|
| reference_pairs = 0 | 46 | 43 | 45 | 23 | 1 |
| reference_pairs >= 1 | 125 | 125 | 125 | 125 | 0 |

Only **one** view in the whole transfer set (f65r) has no exact and no near duplicate at page level in either ZL or IT - and its detector proposal is unmapped, so it cannot be adjudicated either. The reference's "absence" stratum is 43/46 (93%) contaminated by exact duplicates and 45/46 (98%) by near duplicates: it measures the incompleteness of the map and the strictness of the reference rule, not the absence of repeated shapes.

### D. ZL and IT do not agree on word boundaries

- 3,589 paired locus lines have >= 2 tokens in both editions; 2,226 (62.0%) have exactly the same concatenated character stream.
- Of those 2,226, **601 (27.0%) place word boundaries differently** (pre-registered threshold: 5%). Mean Jaccard distance of boundary sets: 0.044.
- Direction: 493 net merges (two ZL words = one IT word) vs 219 splits; 420 lines contain a merge, 202 a split. On these lines ZL has 17,937 tokens vs IT 17,663.
- GC (v101, different alphabet) has 4.6% more tokens than ZL on 3,932 shared lines (32,133 vs 30,718); mean tokens per line: ZL 7.25, IT 7.27, GC 7.58.

The Allen map used as reference is derived from ZL, so the 27% ZL/IT disagreement is a lower bound on the uncertainty of the "word" boxes that the shape matcher is scored against.

### E. Image data a full execution of Q32 needs

The IIIF service is available (verified: f1r full-size JPEG, HTTP 200, image/jpeg, 2,309,265 bytes; 400 px version 40,754 bytes; dimensions 2972 x 3766 from inventory.csv). A complete execution of Q32 would need:

1. **Absence control (images):** the 179 transfer JPEGs + the pilot f38r/f38v (inventory.csv gives oid, URL, size, sha256), the ink masks/threshold choices of the detector, and a set of views that are duplicate-free **by an a-priori shape-independent criterion** - which, per section C, does not exist in the manuscript: only 1 of 171 matched views (f65r) is transcriptionally duplicate-free. Feasible alternatives: (i) synthetic negatives with realistic parchment texture and dense near-duplicates (the Omniglot control has neither), or (ii) a pre-registered "no-repeat" injection: take real pages and mask/erase all repeated groups, then require abstention.
2. **Independent boundary annotation (images):** manual segmentation of a sample of lines by >= 2 annotators blind to EVA/ZL/IT, with inter-annotator agreement measured; the pinned Allen map (research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/) to compare against; and the same annotation expressed as ink boxes so that the detector's rectangles can be scored against it. The 27% ZL/IT disagreement (section D) and the 94/179 unmapped proposals (section B) show why ZL + IT + map cannot serve as three independent annotations.
3. **Replay:** the study's detector code (recurrence.py, predict131.py, calibrate131.py, ...), the Omniglot strokes_evaluation.zip (sha256 17185a39...070b), and Python/NumPy/OpenCV as in METHODS.

## Limitations

- The shape-level notion of "duplicate" cannot be computed from text. My duplicate counts are a transcription proxy: two identical EVA strings can be written differently, and two different strings can look alike (the study itself reports shor vs chor as a false match). The proxy is therefore a lower bound in one direction and not a ground truth in the other.
- The 8 unmatched foldout-part pages are excluded from C/D; they are among the pages where boundaries are most uncertain.
- AUC tests use the first proposal only (as published) and are affected by the mapping filter: "exact" and "different" are only observable when the proposal maps to the reference.
- No image-based shape experiment was run here; section E documents what would be needed rather than claiming a replay.

## Next test

Pre-register an abstention threshold on the existing detector scores and evaluate it on (i) Omniglot unique pages and (ii) a new synthetic negative set with dense near-duplicates and parchment-like background. Separately, annotate 100 lines twice, blind, and measure inter-annotator boundary agreement; only if that agreement is high can the annotation be used to arbitrate the 27% ZL/IT disagreement.

## Résumé (français)

**Question.** L'étude 131 repère des formes répétées sans alphabet, mais il lui manque (a) un vrai contrôle d'absence de doublons et (b) une annotation indépendante des frontières de mots. **Source.** docs/PISTES.md et research/2026-12-15-encre-seule (alxbouchard/voynich-research). **Données.** Tables publiées de l'étude + transcriptions ZL, IT, GC. **Méthode.** Pré-enregistrement, réplication du contrôle Omniglot, audit des 179 vues, doublons côté transcription, comparaison des frontières ZL/IT sur les lignes à chaîne de caractères identique. **Résultats.** Sur les 50 vues sans paire de référence, aucune n'est un vrai contrôle d'absence : 43/46 vues appariées ont des doublons exacts (page) et une seule vue (f65r) est exempte de doublons, avec une proposition non cartographiée. L'AUC du score absence/présence est 0,70. ZL et IT placent différemment les frontières sur 27 % des 2 226 lignes comparables. **Limites.** Le doublon de forme n'est pas observable dans le texte. **Test suivant.** Seuil d'abstention pré-enregistré sur des négatifs synthétiques réalistes + annotation aveugle des frontières par deux annotateurs.
