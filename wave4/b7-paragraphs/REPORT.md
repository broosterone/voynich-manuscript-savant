# B7 paragraph structure: initial and final word slots in the Voynich text

Workstream B7 of the Voynich assault, 2026-12-16. Folder: `wave4/b7-paragraphs/`.
Pre-registration: `PRE-REGISTRATION.md`, written before any word-level paragraph
statistic was computed (one amendment on Latin corpus sizes, made before any Latin
statistic). No word is assigned a meaning anywhere.

## Question

Do the paragraph boundaries of the Voynich text define word-position slots?

1. Are paragraph-initial words drawn from a different distribution than the first
   words of other lines, i.e. is there a paragraph effect beyond the known
   line-start effect?
2. Are paragraph-final words different from other line-final words?
3. How long are paragraphs?
4. Do these effects exceed a null that keeps every line's words and length, the
   number of paragraphs per page, and only randomises where the boundaries fall?
5. How do the effects compare with Latin prose paragraphs?

## Data

| file | alphabet | paragraphs | P lines in spans | clean words | word types |
|---|---|---|---|---|---|
| ZL3b-n.txt (md5 1b9c653b4194b6841cb2f010558de1c8) | EVA- | 740 | 4,117 | 34,767 | 6,979 |
| IT2a-n.txt (md5 0e7b3a6a3053c7d35a52feed8ff103de) | EVA-T | 772 | 4,118 | 34,411 | 7,069 |

Shared read-only files in `tmp/voynich-2026-12-16/`. ZL is the primary
transcription, IT the replication. Sections (page comments, inherited by IT from
ZL): text-only 323, herbal 247, biological 86, pharmaceutical 40, astronomical 36,
other 8. Currier language: A 234, B 479, undetermined 27. There are no P-type
paragraphs on the zodiac pages: their circular text is C-type and is excluded by
the paragraph definition.

Latin controls from Project Gutenberg: Caesar, *De Bello Gallico* I-IV (#218,
md5 decf29b36e813dd1dd592ff2a02df3bf) and V-VIII (#18837,
md5 822bbe7d6d6dc223d198dca0297e78f9), pooled = 459 paragraphs, 51,105 words;
Augustine, *Confessiones* (#33849, md5 fcb248f46a820691ff12207ed04ed040),
1,105 paragraphs, 120,994 words.

### Paragraph definition

IVTFF 2.0 section 6.9: paragraphs are delimited by `<%>` at the start of the
first line and `<$>` at the end of the last line, in alternating pairs. Both files
satisfy this exactly (740 / 772 pairs, all marks line-initial or line-final, no
span across a page). The IVTFF meta prefixes are **not** usable for segmentation:
461 of the 740 ZL paragraph starts carry `+P0`. Only P-type lines contribute
words; 13 ZL P lines outside any span are excluded and the few label lines inside
spans (6 ZL, 5 IT spans, mostly f49v) are skipped.

Tokens are clean if, after lowercasing, they match `^[a-z]+$` (IVTFF uncertain
readings take the first option, ligatures are expanded, `?`/`@`/digits dropped).
Line breaks are word boundaries: concatenating the last and first token across
4,128 adjacent line pairs gives a known word type 73 times, against a
random-pairing null of 67.5 (1000 draws, max 94).

## Method

Samples per paragraph: `initial` = first clean word; `final` = last clean word;
`cont_init` = first word of each non-first line; `nonfinal_finals` = last word of
each non-last line; `rest` = all words but the initial.

Pre-registered confirmatory statistics (ZL first, then IT):

- **S1** - TVD between the initial-word and cont_init-word distributions
  (line-controlled concentration).
- **S2** - gallows enrichment: odds ratio for first letter in {p, t, k, f},
  initial vs cont_init.
- **S3** - TVD between the final-word and nonfinal_finals distributions.
- **S4** - Jaccard overlap of the top-10 initial and top-10 final word types.

Null model: within each page, the sequence of lines and their words is kept
exactly, as is the number of paragraphs k; k-1 cut points are drawn uniformly
among the n-1 gaps (1,000 shuffles, seed 20261216). A length-matched variant keeps
the observed multiset of paragraph lengths. Decision rules: effect thresholds
(S1, S3 >= 0.10; OR >= 1.5 or <= 0.67; S4 outside the central 95%), permutation
p <= 0.01, Holm correction at 0.05 over the four tests, and replication in IT
(p <= 0.05, same direction).

## Results

### 1. Segmentation and paragraph lengths

ZL: 740 paragraphs, mean **5.56 lines** (sd 3.93, CV 0.707, median 4, Q1-Q3 3-6,
max 32), mean **46.98 words** (sd 34.99, CV 0.745, median 39, Q1-Q3 28-55, max
368). 9.9% are 2-line, 11.0% have >= 10 lines, none is 1-line in ZL.
IT: 772 paragraphs, mean 5.33 lines (CV 0.730) and 44.57 words (CV 0.768),
3.6% 1-line.

ZL/IT agreement, matching paragraphs by start locus: 724 matched (16 ZL-only,
48 IT-only), Spearman **rho = 0.930** for word counts and 0.937 for line counts,
mean absolute difference 3.24 words on a mean of 47.2 (6.9%), identical line
count for 92.7%.

Exploratory (not pre-registered): under the boundary shuffle the word-count CV
would be 0.908 (95th pct 0.953); the observed 0.745 means paragraph lengths are
more even than random cuts of the same lines. The Latin comparison: Caesar's
paragraph CV 0.438 [0.412, 0.461] (Voynich above), Augustine's 0.797 [0.738,
0.863] (Voynich within).

### 2. Paragraph-initial words

740 initial tokens, 576 types (IT: 772, 584; 470 types shared; 9 of the top 10
agree). Initial-word entropy is 8.94 bits versus 9.22 for cont_init and 10.21 for
all words.

**Gallows.** 608/740 initial words start with a gallows letter (82.2%, 95% CI
79.2-84.8): p 331, t 169, k 77, f 31. Only 293/3,377 cont_init words do (8.7%,
95% CI 7.8-9.7) and 8.0% of all words. **OR = 48.5** (bootstrap 95% CI
38.7-59.9; null mean 3.03, null 95th pct 3.32). IT: OR 45.9 [36.9, 58.1], null
3.11.

Top initial words (ZL), with enrichment over their overall frequency: pol 10
(26x), tchedy 10 (14x), tol 8 (8.7x), pchedar 7 (33x), polaiin 7 (41x), pcheol 6
(26x), pchor 6 (23x), pchedy 5 (6.5x), pcheor 5 (47x), polchedy 5 (34x). All ten
start with p or t.

**S1 = 0.9027** (bootstrap median 0.918, 95% CI 0.902-0.931; resampling with
duplicated paragraphs inflates TVD, so the interval is indicative only) against a null mean
of 0.6539, 95th pct 0.671, 99th pct 0.679, max 0.684: **p = 0.000999**, excess
0.249, normalised excess 0.72. Length-matched null 0.6898 (95th pct 0.707),
p = 0.000999. IT: S1 = 0.8999, null 0.6561, p = 0.000999. First-letter TVD is
0.736 against a null of 0.221.

The pre-registered null is conservative: the first line of every page is always a
block start, in the observed data and in the null, and those lines are
gallows-rich. A global shuffle ignoring pages (exploratory) gives a null of
0.599, i.e. an excess of 0.30.

### 3. Paragraph-final words

740 final tokens, 512 types. Top finals: daiin 30 (4.05% of finals vs 2.35%
overall, 1.7x), chedy 11, shedy 11, chey 9, cheody 7 (4.0x), dy 7, qokeey 7,
okaiin 5, okain 5, olor 5 (8.7x). Only 3.6% of finals start with a gallows letter.

**S3 = 0.7042** against a null mean of 0.6150, 95th pct 0.631, 99th pct 0.638:
**p = 0.000999**, excess 0.089, normalised excess 0.23. IT: 0.6974 vs 0.6079,
p = 0.000999.

**S4**: the top-10 initial and top-10 final sets are disjoint, Jaccard 0, against
a null mean of 0.114 (central 95% 0.053-0.176, max 0.25): **p = 0.002**, below
the null. At type level only 27 of the 576 initial types ever occur as a final.

### 4. Confirmatory summary

| test | ZL observed | ZL null (mean [95%]) | p | Holm | IT observed | IT null | replicated |
|---|---|---|---|---|---|---|---|
| S1 initial TVD | 0.903 | 0.654 [0.671] | 0.001 | 0.004 | 0.900 | 0.656 | yes |
| S2 gallows OR | 48.5 | 3.03 [3.32] | 0.001 | 0.004 | 45.9 | 3.11 | yes |
| S3 final TVD | 0.704 | 0.615 [0.631] | 0.001 | 0.004 | 0.697 | 0.608 | yes |
| S4 initial/final overlap | 0.000 | 0.114 [0.053-0.176] | 0.002 | 0.004 | 0.000 | 0.102 | yes |

All four thresholds, the Holm correction and the IT replication criterion are
met. The gallows test was pre-registered one-sided for enrichment; the depletion
side is not tested (p_less = 1).

### 5. Latin control

Word-matched subsamples (whole paragraphs, matched to the Voynich word count;
2.5-97.5 percentiles), Voynich value and position:

| corpus | statistic | Latin subsample | Voynich (ZL) | position |
|---|---|---|---|---|
| Caesar | S1 | 0.882 [0.870, 0.895] | 0.903 | above |
| Caesar | S1b | 0.843 [0.830, 0.857] | 0.922 | above |
| Caesar | S3 | 0.957 [0.950, 0.965] | 0.704 | below |
| Caesar | first-letter TVD | 0.245 [0.214, 0.274] | 0.736 | above |
| Augustine | S1 | 0.821 [0.801, 0.840] | 0.903 | above |
| Augustine | S1b | 0.742 [0.717, 0.767] | 0.922 | above |
| Augustine | S3 | 0.897 [0.879, 0.915] | 0.704 | below |
| Augustine | first-letter TVD | 0.164 [0.124, 0.203] | 0.736 | above |

IT gives the same positions. By raw TVD the Voynich initial-slot effect is as
strong as, or stronger than, Latin prose; the final-slot effect is far weaker.
Caveat: TVD has a large rare-type noise floor, and the Latin global-shuffle null
(exploratory) is 0.783 for Caesar versus 0.599 for the Voynich, so the excess
over chance is relatively larger in the Voynich (0.30) than in Caesar (0.08);
TVD values from corpora with different vocabulary sizes are not on one scale.

### 6. Sections and Currier languages (descriptive)

S1 observed against its section null mean: herbal 0.935/0.814 (247 paragraphs),
pharmaceutical 0.951/0.892 (40), astronomical 0.938/0.917 (36), biological
0.922/0.724 (86), text-only 0.941/0.701 (323), other 0.955/0.944 (8). The
paragraph effect is present everywhere, but in the astronomical section the
observed S1 (0.938) is below its own null 95th percentile (0.947), i.e. not
distinguishable from random boundaries there; the largest excesses are in
text-only and biological.

Currier A: 234 paragraphs, S1 0.922, OR 51.1. Currier B: 479 paragraphs, S1
0.914, OR 57.0. The effect is not an A/B artefact.

## Interpretation, kept minimal

Paragraph-initial position is a strong grammatical slot: over four fifths of
paragraphs begin with a gallows-initial word type, ten times their overall
share. Paragraph-final position is a real but much weaker slot, and the initial
and final vocabularies are nearly disjoint. This complements B6 (line grammar), which found position
effects five times their generator controls but with a small NMI (0.012): the
paragraph-initial slot is a much sharper class-level constraint than ordinary
line position. Latin prose shows the same qualitative initial-slot
effect, with a far stronger final-word signature and a much weaker first-letter
signature than the Voynich. No meaning is implied.

## Limitations

- Paragraphs are transcriber decisions (IVTFF 6.9): ZL and IT differ by 32
  paragraphs, and the ZL/IT agreement is high but not perfect.
- Section labels are inherited from ZL's page comments; the zodiac section has
  no P-type paragraphs because its text is circular (C-type).
- TVD is sensitive to rare types. The permutation nulls calibrate this within a
  corpus, but cross-corpus TVD comparisons (Latin vs Voynich) are not on a common
  scale; the first-letter TVD and the gallows odds ratio are less affected.
- Words broken across manuscript lines, if any, are counted as separate tokens;
  the line-break test found no evidence of continuation.
- The Latin controls are classical prose in modern editions with typographic
  line breaks, not medieval manuscripts; Caesar and Augustine also differ from
  the Voynich in genre and date.
- One manuscript, one text: no independent Voynich-like corpus exists.

## Next test

Whether the initial word depends on the preceding paragraph's final word
(paragraph chaining). A language-like text should show final-to-initial
dependence across paragraph boundaries; a generator without long-range structure
should not. The same test can be run on the Timm/Schinner self-citation
generator, whose controls already produce no position structure in B6.

## Reproduction

```
cd wave4/b7-paragraphs
python3 src/build_dataset.py    # paragraphs_*.jsonl, lines_*.jsonl
python3 src/analyze.py          # analysis_summary.json, nulls, top words, ZL/IT agreement
python3 src/latin_control.py    # latin_control.json
python3 src/addendum.py         # addendum.json (exploratory)
python3 src/bootstrap_ci.py     # bootstrap_ci.json
```

`src/ivtff.py` is adapted from `wave1/b1-corpus/src/ivtff.py` (read-only source,
same project). `src/explore_*.py` and `src/structure_check.py` are the structural
checks made before the pre-registration.

Deliverables in `data/`: paragraphs/lines JSONL, analysis summary, null
quantiles, top-word tables, TVD details, Latin control, addendum, bootstrap CIs,
ZL/IT agreement.
