# Q27 candidate rows - PRE-REGISTRATION

Workstream **Q27 candidate rows**, wave 11, Voynich assault, 2026-12-16. This document is
written before any outcome statistic of this workstream was computed. The only numbers
present at registration are set sizes and reconstruction checks (section 3). No word is
assigned a meaning.

## 1. Question and source

Q27 from `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (source: `docs/PISTES.md`,
"Apres l'etude 136", 2026-12-15, repo state open):

> S136: a table can leave several candidate rows for one form; how can the right row be chosen?

Original context, study 136 (`research/2026-12-15-deux-lectures/RAPPORT.md`) and the PISTES note:
the lossy-generator table (GenB) can produce one surface form through several rows; even a
unique cut can leave the choice of rows (study 136: 135 of the 208 unique cuts in its 1690-form
population). The PISTES follow-up says that attributing a concept to a row would require
checking its recurrence "where the same thing is designated".

## 2. Data

Read-only shared transcriptions, copied into `data/`:

| file | source | role |
|---|---|---|
| `IT2a-n.txt` | `tmp/voynich-2026-12-16/IT2a-n.txt` (EVA-T) | builds the GenB law (same corpus as study 136) |
| `ZL3b-n.txt` | `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-) | independent space judgement for Part C |
| `sub4_decomposition.json` | upstream `analysis/slot4_decomposition.json` at commit b07cd8d | S4 sub-slot counts |

The upstream code is used only as a specification, re-implemented in `src/`:
`scripts/slot_analysis.py` (slot regex), `scripts/parse_ivtff.py` (word extraction),
`scripts/synthetic_generator.py` (GenB), and the study-136 reconstruction `table136.py`.

## 3. Model and reconstruction checks (done before registration)

A **row** is the tuple `(S1,S2,S3,S5)` of Stolfi slots of an admissible IT word; a form is
produced as `S1+S2+S3+x+y+z+S5` with `x,y,z` drawn from the S4 sub-slot distributions, or
`d` if the concatenation is empty. The weight of one path is `n(row)*n(x)*n(y)*n(z)`.

Reconstruction, matching the published study-136 asserts: **879 rows, 29,973 admissible IT
tokens, 51,068 distinct forms, 52,740 paths**, total weight `29973*29420^3`. Any future
mismatch would invalidate the study, not the question.

## 4. Part A - ambiguity census (descriptive)

For every admissible IT occurrence `w`, compute the row posterior over all paths producing
`w`. Report: share of occurrences with >1 candidate row, share of types, MAP posterior
share distribution, posterior entropy, ties.

**P1 (prediction, not a decision):** at least 20% of occurrences have more than one
candidate row. Also report our analogue of study 136's "unique cut, several rows" count
(forms with exactly one two-reading cut `j` such that `w[:j]` and `w[j:]` are both in the
form support); this is our own population, not their 1690-form set.

## 5. Part B - row recovery with known truth (simulation controls)

Sample 20,000 paths from the exact law (row by count, then S4 by count), produce `w`, keep
the draws with at least two candidate rows. Rules compared on each ambiguous draw:

- **MAP**: highest row posterior; a tie is an abstention counted as a miss.
- **SPLIT**: highest marginal posterior over the pair of internal boundaries
  `(cut1,cut2)`, then MAP row inside that pair.
- **ATTEST**: score a row by `sum log(1+count(piece))` over the pieces `S1,S2,S3,x,y,z,S5`
  that are attested as whole IT tokens; highest score, ties by posterior.
- **RANDOM**: uniform candidate row.
- **ORACLE**: the true row (ceiling).

**B1 (control, under the law):** MAP is Bayes-optimal by construction; a rule "beats MAP" if
it gains at least 5 points with McNemar p<=0.01. If ATTEST or SPLIT does, the implementation
or the sampling is rejected and no manuscript claim is made. Calibration: MAP posterior
buckets (0.2 wide) must match accuracy within 10 points when a bucket has at least 200
cases; otherwise the posterior is declared miscalibrated and reported as such.

**B2 (misspecified prior):** same draws but rows sampled uniformly over the 879 rows. The
gain of each rule over MAP is reported; ATTEST is called *prior-robust* only if it gains at
least 5 points here and loses at most 2 under B1.

## 6. Part C - external criterion: ZL spaces at row boundaries

**Evaluation set E (fixed now).** IT and ZL lines whose cleaned character sequences are
identical (IVTFF markup removed, `[a:b]` resolved to `a`, `{ }` removed, `?` flagged,
`<->` treated as a separator). Tokens touched by `?` or `[` are excluded. E keeps the tokens
that are producible by the law (at least one candidate row). Set sizes at registration:
**16,054 tokens, 296 internal ZL separators** (289 tokens with separators; 10,882
single-row and 4,883 multi-row tokens without an internal separator; 231 single-row and
51 multi-row tokens with exactly one; 7 tokens with two). A separator is a dot or a comma
in ZL; the two are recorded separately.

**C1 (primary, separator recall).** Pool all internal ZL separators. A separator is a hit
if its position equals `cut1` or `cut2` of the MAP row. Compare with:
- **U (matched uniform)**: for each token, the exact expected hit rate if as many positions
  as the MAP row has boundaries were drawn uniformly among the token's internal positions,
  weighted by the token's separator count;
- **R (random candidate row)**: 9,999 draws of a uniform candidate row per token, same
  boundaries;
- **ANY (ceiling)**: hit if any candidate row has a boundary there.

**Decision C1:** MAP is *supported* only if recall >= 50%, at least 10 points above U, and
the separator-shuffle permutation test (positions shuffled within each token, 9,999
permutations, one-sided) gives p <= 0.025. Separately for dots, commas, `cut1` alone,
`cut2` alone, and all four slot boundaries (row boundaries plus the two S4 sub-slot
boundaries) as secondary outcomes; none of these changes the primary verdict.

**C2 (row choice proper, multi-row tokens only).** Among tokens with >1 candidate row and at
least one separator, compare MAP row recall with RANDOM candidate row and with ANY. With
~51 one-separator tokens this is underpowered; it is reported descriptively with a
permutation p, and is called *supported* only with a >=10 point gain and p<=0.05.

## 7. Part D - recurrence where the same thing is designated

Operationalisation without meaning: two different surface forms generated by the same row.
Draw a row from the law, then two independent S4 triples, giving `w1` and `w2` (200,000
draws, keep cases where `w1` alone has >1 candidate row). Compare:
- **SINGLE**: MAP row of `w1`;
- **POOLED**: argmax over rows of `P(w1|row)*P(w2|row)` under the row posterior;
- **ORACLE**: true row.

**Decision D:** pooling is *supported* only if it gains at least 5 points over SINGLE with
McNemar p<=0.01. Note the circularity: in the manuscript the grouping "same thing" is
exactly what the row would provide, so even a positive result would only show a possible
gain given an oracle grouping.

## 8. Controls summary

1. Positive: ORACLE ceilings in B1 and C1; fabricated draws with known row.
2. Negative: RANDOM row, matched uniform positions, separator shuffles.
3. Implementation: `src/build_law.py` reproduces the published counts; candidate
   enumeration is cross-checked by brute force on 500 random forms; the sampler is checked
   against the exact path weights for the 100 most probable forms.
4. Transcription: the law comes from IT, the spaces from ZL; no ZL space is used to build
   the law or to choose a threshold.

## 9. Thresholds and honest expectation

All main tests are one-sided at 0.025. Every outcome is reported, including abstentions and
negatives. Power: C1 has 296 separators, so it detects a large alignment effect but not a
small one; an inconclusive C1 is written "inconclusive", never "supported". B1 compares
rules on the order of 10^4 ambiguous draws and is well powered.

Prior expectations at registration (no outcome computed): MAP will be best under the law
in B1; most forms will be row-ambiguous; C1 is genuinely uncertain because a ZL space may
mark a two-reading junction rather than a slot boundary; D is expected to help only
slightly because two forms of the same row share most of the row.
