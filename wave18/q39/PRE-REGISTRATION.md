# Q39 - PRE-REGISTRATION

Workstream Q39, wave 18, Voynich assault, 2026-12-17.
Folder: **wave18/q39/**. Written before any distance, rank or decomposition
value was computed. No word is assigned a meaning anywhere.

## Question

Open question Q39 of the Codex register (**docs/PISTES.md**, after study 124):

> Les 43 pages publiees rendent possible une verification distincte de la proximite
> des langues. Separer l'effet de longueur de celui de la repetition des signes et
> mesurer ce qui subsiste selon la transcription.

Operational reading: in the Hauer-Kondrak repetition-profile comparison (Codex
study 125), the distance between a Voynich transcription and a reference
language mixes two things - how word **lengths** are distributed, and how
**signs repeat inside words** at a given length. The published decomposition
exists for one Reddy reading only (total 0.0202137 = length 0.0123830 +
within-length 0.0078306 vs Hebrew), and the equal-length table shows the Hebrew
rank moving between 1 and 53 depending on the reading. Q39 asks for the
decomposition **per transcription** and for what remains after the length
component is removed.

## Data (read-only copies in **data/**)

| id | file | provenance |
|---|---|---|
| ZL | ZL3b-n.txt | Yale transcription, EVA- (shared read-only set) |
| IT | IT2a-n.txt | Yale transcription, EVA-T (shared read-only set) |
| GC | GC2a-n.txt | Claston v101 (shared read-only set) |
| RK | voy.b.paged.wds | Sravana Reddy 2011 corpus, 43 pages, SHA-256 723cb274...a0ee4 (matches queries.csv) |
| REF | udhr/udhr-*.txt (388 files) | SeedLing UDHR, SHA-256 of tar df1f1819...eb25e |

The reference text for Hebrew is **udhr-heb.txt** (1,275 words). All 388 SeedLing
files are used as references; no language is selected after seeing a distance.

## Readings (per transcription)

Strict tokens: P-type IVTFF lines only; primary expansion of [a:b]; a token is
kept only if every character belongs to the transcription alphabet (EVA a-z;
v101 letters and digits, case preserved), it carries no parser flag (uncertain
reading, illegible reference, ligature, apostrophe, question mark), and neither
adjacent separator is the uncertain comma. Reddy groups are kept as published.

| id | corpus | units |
|---|---|---|
| RK-raw | RK | published characters (including *) |
| RK-clear | RK | published characters, groups with * dropped |
| ZL-char | ZL | EVA characters |
| ZL-unit | ZL | composite EVA units merged (cth ckh cph cfh ch sh iii ii eee ee, greedy) |
| IT-char | IT | EVA characters |
| IT-unit | IT | composite EVA units merged |
| GC-v101 | GC | native v101 characters |

Token counts are recorded in **data/token_counts.json** at run time.

## Statistic (fixed definitions, Hauer-Kondrak 2016)

- Word pattern: character multiplicities sorted descending, e.g. FCC89 -> 2,1,1,1.
- p, q: normalised pattern distributions of query and reference.
- B_P = sum_k sqrt(p_k q_k); B_L: same on the length marginals.
- d_total = -ln B_P; d_length = -ln B_L; d_within = -ln(B_P / B_L)
  (exactly d_total = d_length + d_within).
- Equal-length distance: -ln((B_3+B_4+B_5+B_6)/4), where B_k compares the
  within-length normalised pattern distributions; a reading is eligible only if
  reference and query each have at least 20 and 10 observations at each of the
  four lengths.
- Reference cleaning replicates the published Perl run: plaintext is lowercased
  and the characters ^ , . ' " ; : - ( ) ! [ ] < > ? & # - 0-9 * \ are removed
  before whitespace splitting; words longer than 50 characters are skipped.

## Anchors and controls (decided now)

- **A1 replication anchor.** RK-raw vs Hebrew must reproduce the published
  values total 0.02021367, length 0.01238303, within 0.00783063 to within 1e-6.
  If it does not, the report gives the achieved values, diagnoses the cause
  (reference file version, cleaning) and marks all rank comparisons as a
  re-implementation rather than a replication.
- **C1 sign-substitution invariance.** A random bijection of the signs of a
  reading must leave every distance unchanged (|difference| <= 1e-12): the
  profile statistic cannot see *which* sign repeats.
- **C2 within-word shuffle.** For RK-raw and ZL-char, 200 shuffles of the signs
  inside each word keep every length exactly (so d_length is unchanged) and
  destroy the repetition profile. Pre-registered: d_within of the observed text
  to Hebrew must be at or below the 5th percentile of the 200 shuffle values for
  the repetition structure to count as Hebrew-like beyond chance.
- **C3 known-answer attribution.** (a) Hebrew with signs shuffled inside words:
  d_length must be 0 and d_within > 0. (b) Hebrew with one fresh novel sign
  appended to every word: lengths all shift by one, the within-length pattern
  shape is preserved, so d_length must be > 0 and d_within must be smaller than
  for (a). These two check that the decomposition attributes a known length
  change to d_length and a known repetition change to d_within.
- **C4 language controls.** Distances to English (udhr-eng.txt) and to Latin
  (udhr-lat.txt) are reported next to Hebrew for every reading, with no
  decision rule: they show whether the Hebrew values are distinctive at all.
- **C5 reading sensitivity.** RK-clear and the unit variants are reported; no
  reading is selected as decisive afterwards.

## Decision rules (pre-registered)

For each of the 7 readings, vs Hebrew:

- **LENGTH-DOMINATED** if d_length >= d_within.
- **REPETITION-SURVIVES** if the equal-length Hebrew rank is <= 10 among
  eligible references.
- **REPETITION-WEAK** if that rank is > 50.
- **AMBIGUOUS** otherwise.

Across the 7 readings:

- **TRANSCRIPTION-SENSITIVE** if max(equal-length rank) - min(equal-length
  rank) > 20.
- Q39 overall: **CLOSED - length explains it** if every reading is
  LENGTH-DOMINATED and REPETITION-WEAK; **CLOSED - repetition survives** if
  every reading is REPETITION-SURVIVES; **PARTIAL** otherwise, and the exact
  per-reading pattern is reported.

These thresholds are conventions fixed in advance to keep the verdict honest,
not estimates of a language. A surviving profile signal cannot identify a
language: the Codex study itself found that 30 no-message copyist simulations
pass the same Hebrew test, and the profile deliberately forgets which sign
repeats.

## Outputs

REPORT.md (English, short French abstract), PRE-REGISTRATION.md, src/ (code),
data/ (inputs, results.json, controls.json).


## Amendment 1 (2026-12-17, before any rank result)

The pre-registered A1 anchor was first computed with the SeedLing reference set
(388 files): RK-raw vs Hebrew gave total 0.024646 (length 0.016092, within
0.008554) instead of the published 0.020214. The original Perl driver of Hauer
and Kondrak, run unmodified on the same inputs, gives exactly the same 0.0246459
in Python and in Perl, so the implementation is not the cause: the published run
used the 2021 HistoCrypt training archive (380 files), whose Hebrew file differs
from SeedLing's. The archive was downloaded (SHA-256 83c09550..., as pinned by
the Codex METHODS) and the anchor now reproduces exactly
(0.0202136698725148). The 2021 archive therefore becomes the primary reference
set and SeedLing stays as a sensitivity. No decision rule changes.
