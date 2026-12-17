# Pre-registration - Q21: can one of the eight repeated weights be read?

Date: 2026-12-16, ~23:58 Europe/Ljubljana. Workstream Q21, wave16/q21.

## Question

Q21 (OPEN_QUESTIONS_MAP, from docs/PISTES.md "Après l'étude 142"): the eight
weights repeated in one preparation give a controllable constraint; the `qoka`
beginnings do not allow one of them to be read. Another explicit link in the same
manual could guide comparison between the zodiac sign notices. Can one of the
eight repeated weights be read?

## Source study

alxbouchard/voynich-research, research/2026-12-15-poudres-et-mesures (study 142):
RAPPORT.md, PROTOCOLE.md, METHODS.md, DIAGNOSTIC.md, poids.csv and resultats/.
Its historical witness is a powder transmitted by two 15th-century copies
(Penn LJS 463 f71v; Heidelberg Cpg 291 f59r) with eight uses of the unit `lot`
and a quantity before each. Study 142 tested the necessary condition "5 AU + 2 BU
+ 1 CU, any order, any gaps, both directions" on 261 starred pharmaceutical
paragraphs of ZL3b-n and IT2a-n.

## What was already inspected before this registration (honesty note)

- Study 142's report, protocol, methods, diagnostic and result tables were read,
  including its negative results (0 strict two-field solutions in both editions;
  3 ZL paragraphs only under free wildcard replacement; 13 paragraphs under the
  continuous no-space model, reduced to a transcription-convention artefact by
  the first+last-letter control; the two interior cases f107v.11-15 and
  f111v.1-25 with candidate R=`akoq`, X=`i`).
- Our wave1/b2-zodiac REPORT.md was read: month names are not encoded in either
  transcription; no token recurs across zodiac diagrams beyond the permutation
  null; no fixed clock position for recurring labels.
- The shared ZL3b-n.txt, IT2a-n.txt and GC2a-n.txt transcriptions and the S142
  paragraph boundary table (paragraphes.csv) are available locally.
- No new statistic of this workstream has been computed yet.

## Data

- ZL3b-n.txt (EVA, Zandbergen-Landini), IT2a-n.txt (EVA-T, Takahashi),
  GC2a-n.txt (v101, Currier/Grove) - shared read-only copies in data/.
- paragraphes.csv: study 142's 261 paragraph boundaries per edition (start/end
  locus), used only to delimit the same paragraphs.
- poids.csv: the manual readings of the eight quantities before `lot`.

## Token definition

As in our earlier waves and in study 142's strict reading: a token is a run of
EVA characters between '.', ',', '-' and whitespace, after removing <!...>
annotations, <%>, <$> and @nnn; [a:b] -> a; {xyz} -> xyz; a token still
containing ?, !, @ or a digit is invalid (None). Case-folded.

## Registered tests

All tests are run with my own code in src/; study 142's motifs142.py is used
only as an independent cross-check of the strict search.

T1 (weight multiset - descriptive). Read the eight normalised quantities of each
historical copy from poids.csv. Registered claim to check: both copies have the
same multiset {3,3,2,1,1,1,1,1} = 5x1 + 2x3 + 1x2, and differ only in where the
single 2 sits. If so, the (5,2,1) capacities are exactly the copy-invariant
content of the witness.

T2 (strict two-field replication). For every one of the 261 paragraphs in ZL
and IT: for every unit U (a token), take the list of two-field blocks
(amount, U) and find the largest number k of pairwise disjoint blocks usable
with three distinct amount classes A, B, C of capacities (5,2,1) (exact DP over
count vectors, both directions). Primary outcome: number of paragraphs with
k = 8. Secondary: the distribution of k_max over paragraphs. Prediction from
study 142: 0. A positive result (any k = 8) would contradict study 142 and is
reported as such.

T3 (stem specificity of the candidate). In f107v.11-15 and f111v.1-25 (ZL and
IT), use study 142's exact continuous model (their motifs142.continuous with
model 'R') to enumerate every stem R with a valid nested certificate R/XR/XXR
and no barrier. Count distinct R by length. Decision rule fixed in advance: the
candidate `qoka` can be treated as a reading only if it is the unique R of its
length or ranks in the top 5% of R by a pre-declared score; otherwise it is one
arbitrary member of a large family and cannot be read as a weight.

T4 (third edition). For the two interior cases, check in GC2a-n whether the
same `qoka` family occurs at the same loci (f107v.11-15, f111v.1-25) and
whether the nested family with stroke `i` exists there. Decision: if GC does
not contain the family, the case is transcription-dependent; if it does, the
case survives one more edition but remains unreadable without an anchor.

T5 (zodiac control). Run the same strict two-field search (T2) on each of the
12 zodiac diagrams of ZL and IT as separate texts. Prediction: no diagram
reaches k = 8. This tests the second half of Q21 (whether the weight template
can be compared across zodiac notices) with the only zodiac text we have.

T6 (continuation test). For each `qoka` occurrence in the two interior cases,
record whether the token ends within the block. Control: the same count for
every 4-character stem occurring at least 8 times in the same paragraph.
Decision: if the fraction of stems with zero endings is high under the control,
the "zero endings" argument of study 142 has no discriminating power.

## Interpretation rules fixed in advance

- A negative T2/T3/T4/T5 confirms that no weight can be read from text alone;
  the report must then state exactly what anchor is missing.
- Any positive is reported with its permutation/control value, never as a
  translation.
- No threshold is changed after seeing the results.
