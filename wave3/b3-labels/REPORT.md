# B3 - Label catalog and repetition test

Workstream B3 of the Voynich assault. Date: 2026-12-16. Folder:
`wave3/b3-labels/`. Status: complete.

## Question

Labels are the short text items next to illustrations (stars, nymphs,
plants, jars). Two questions:

1. Can we build a clean label catalog from the two IVTFF
   transcriptions (ZL, IT), split by the six conventional sections?
2. Pre-registered: are repeated labels (the same label text on more
   than one page) **more common than expected from token-frequency
   chance**, when labels are shuffled across pages with page sizes
   kept?

## Data

- ZL: `ZL3b-n.txt` (Zandbergen-Landini, IVTFF Eva- 2.0, v3b), 226 pages.
- IT: `IT2a-n.txt` (Takahashi, IVTFF EvaT 2.0, v2a), 225 pages.
- Both files have the same page inventory except `f116v` (ZL only).
- No shared input was modified.

### IVTFF label conventions

A locus line looks like `<f2r.14,@Lp>  ytoail`. The field after the
comma is `[@+*=]` + text type + qualifier. Text type `L` marks a
label. Both files use the label subtypes `@Lf`, `@L0`, `+L0`,
`@Ls`, `@Lc`, `@Ln`, `@Lz`, `@Lt` (and `*L0`), all treated as
labels here. Cleaning follows IVTFF: remove `<! ...>` comments and
`@nnn;` symbol references, resolve `[a:b]` to the first reading,
strip `{}` braces but keep their content, remove `<->` line-break
markers and `<%>`/`<$>` paragraph markers. Words are split on '.'
and ','. A '`?`' (uncertain character) is kept inside the token so it
cannot spuriously match a certain reading.

Token totals: ZL 602 tokens (467 types), IT 603 tokens (461 types);
the token sets overlap with Jaccard 0.576 (339 common, 128 ZL-only,
122 IT-only). The two transcriptions are similar in volume but differ
in many individual readings, as expected.

## Method

### Sections

Conventional ranges (voynich.nu / Wikipedia description of the six
sections), assigned by folio number:

| Section | Folios |
|---|---|
| Herbal | f1r-f66v |
| Astronomical | f67r-f73v |
| Balneological | f75r-f84v |
| Cosmological | f85r-f86v |
| Pharmaceutical | f87r-f102v |
| Text / recipes | f103r-f116v |

The in-file section comments are recorded in `data/section_pages.csv`
and used only as a cross-check. They disagree at the boundaries:
f57v is commented "cosmological" inside the herbal range (5 label
tokens) and f87r is commented "herbal" inside the pharmaceutical range
(0 label tokens), so the range rule matters very little.

### Pre-registered test

Written in `PRE-REGISTRATION.md` before any repeat statistic was
computed:

- Primary statistic R = number of token types occurring on at least
  two **distinct pages**. Secondary E = sum over types of
  max(0, pages(type) - 1) (repeat-pages beyond the first).
- Null: shuffle the pooled token multiset uniformly across page slots,
  keeping each page's token count. 10,000 permutations, seed
  20261216, one-sided p = (1 + #{perm >= obs}) / (1 + 10000).
- Threshold: alpha = 0.05 per transcription; a positive **claim**
  requires p < 0.025 in both ZL and IT (Bonferroni over two
  transcriptions, per the project's replication rule).
- Pre-declared sensitivities: S1 multi-character tokens only, S2
  tokens without '?', S3 within-section shuffle (each section's own
  multiset shuffled among its pages), S4 = statistic E.

### Controls

`src/self_test.py` runs the same machinery on synthetic corpora with
known answers: i.i.d. tokens (no association), a corpus with planted
cross-page reuse, and a page-specific corpus. Output in
`data/self_test_output.txt`.

## Results

### Catalog

`data/labels.csv` (columns label, page, section, count,
transcription; 1121 rows across ZL and IT), `data/label_loci.csv`
(every label locus, 557 ZL + 547 IT), `data/section_pages.csv`.

ZL label loci / tokens / unique types per section (IT in brackets):

| Section | Pages with labels | Label loci | Tokens | Unique types |
|---|---|---|---|---|
| Herbal | 8 [5] | 87 [83] | 87 [87] | 51 [43] |
| Astronomical | 20 [20] | 120 [118] | 141 [137] | 131 [129] |
| Balneological | 12 [12] | 115 [115] | 125 [127] | 107 [108] |
| Cosmological | 0 [0] | 0 [0] | 0 [0] | 0 [0] |
| Pharmaceutical | 15 [15] | 234 [231] | 247 [252] | 234 [232] |
| Text | 1 [0] | 1 [0] | 2 [0] | 2 [0] |

Observations:

- The cosmological section (f85-f86) contains **no** label loci in
  either transcription; its text is recorded as circular (C) loci.
- The pharmaceutical section holds the most label loci (234 ZL), but
  almost every token there is unique (234 types for 247 tokens).
  The astronomical section is similarly diverse (131 types / 141
  tokens), while the herbal labels are the most repetitive
  (51 types / 87 tokens).
- Only 56 pages (ZL) / 52 pages (IT) carry labels at all.
- Most frequent repeated label texts (ZL): `o` (6 pages, 12
  occurrences), `s` (6, 11), `y` (5, 12), `am` (5, 5), `okol`
  (5, 5), `otedy` (5, 5). IT shows a similar list (`s`, `o`, `am`,
  `otedy`, `otol`, `otoldy`). All repeats are short, common
  strings; no long label repeats many times.
- Duplicate occurrences: ZL 135 (39 same-page, 96 across pages); IT
  142 (45 same-page, 97 across pages). 407/467 ZL types are singletons.

### Shuffle test

`data/shuffle_results.csv` / `.json`. Primary rows:

| Transcription | R observed | R null mean [2.5%, 97.5%] | p (greater) | E observed | E null mean [2.5%, 97.5%] | p (greater) |
|---|---|---|---|---|---|---|
| ZL | 55 | 58.88 [56, 60] | 0.9993 | 96 | 123.88 [118, 129] | 1.0000 |
| IT | 54 | 58.91 [57, 60] | 1.0000 | 97 | 129.99 [124, 136] | 1.0000 |

Sensitivities (R / E, p greater):

| Variant | ZL | IT |
|---|---|---|
| S1 multi-character | 45 vs 46.96, p=0.981 / 68 vs 70.49, p=0.943 | 44 vs 45.98, p=0.984 / 72 vs 73.92, p=0.895 |
| S2 no '?' | 55 vs 58.88, p=0.9995 / 96 vs 123.86, p=1.0 | 53 vs 57.91, p=0.9999 / 96 vs 123.86, p=1.0 |
| S3 within-section | 55 vs 57.66, p=0.987 / 96 vs 107.57, p=1.0 | 54 vs 57.10, p=0.988 / 97 vs 105.78, p=0.9992 |

**Answer to the pre-registered question: No.** Repeated labels are
not more common than token-frequency chance. In both transcriptions
the observed values sit at or below the 2.5th percentile of the null
for R and E (e.g. ZL R 55 < 56; IT R 54 < 57; E 96 < 118 and 97 <
124). A two-sided reading would indicate *fewer* cross-page repeats
than chance, especially in E - but that direction was not
pre-registered, so it is reported as exploratory, not as a claim. No
positive claim survives the pre-registered rule (p < 0.025 in both
transcriptions was not approached in the "greater" direction).

The depletion is largely a single-character effect: after removing
single-character labels (S1), E moves to 68 vs 70.5 (ZL) and 72 vs
73.9 (IT), i.e. near chance. Those single-character labels come
mostly from key-like sequences (f49v, f57v, f69r). For multi-character
label texts, cross-page repetition is statistically indistinguishable
from chance.

### Controls

- i.i.d. corpus: 0/20 seeds gave p < 0.05 (p-values are conservative
  because R is a discrete statistic with many ties).
- Planted cross-page reuse: E rejects in 5/5 seeds (p = 0.0005, the
  permutation floor); R has no power there by construction.
- Page-specific corpus: R p = 1.0 in 5/5 seeds (depletion detected).

So the test machinery is calibrated: no false positives, power in the
E statistic for genuine reuse, and correct behaviour in the depletion
direction.

## Limitations

- R is a weak statistic: it only counts ">= 2 pages" and has no power
  to detect a token spread over more pages than chance (shown by the
  reuse control). E is sensitive to the degree of spread but is
  dominated by frequent short tokens.
- The null preserves page sizes and the global multiset but destroys
  within-page clustering. The observed E deficit therefore says that
  labels cluster within pages more than chance, not that labels carry
  meaning.
- Label loci are unevenly and incompletely recorded. IT omits some
  label loci that ZL has (e.g. f2r labels) and lacks f116v; the two
  files disagree on many individual readings (Jaccard 0.58).
- Single-character labels from key-like sequences are not
  illustration labels; they are included in the primary analysis as
  recorded and removed only in the S1 sensitivity.
- Section assignment is conventional and boundary pages (f57v, f87r)
  are debatable; this does not affect the manuscript-wide shuffle
  test.
- No semantic claim: a repeated string is not evidence of a repeated
  meaning, and a non-repeated string is not evidence of a unique
  meaning.

## Next test

B4 (label-image predictive test): test whether labels next to
depicted objects of the same kind agree more than labels within the
same page generally do. Given this negative result, B4 should
pre-register a within-page null (labels on one page share context) and
use an E-style degree statistic rather than R, on both ZL and IT,
with the same twin-diagram and zodiac-series comparisons.

## Files

- `PRE-REGISTRATION.md` - pre-registered design and thresholds
- `src/ivtff.py` - IVTFF parser, EVA cleaning, section mapping
- `src/build_catalog.py` - builds the catalog CSVs
- `src/shuffle_test.py` - pre-registered shuffle test
- `src/self_test.py` - synthetic known-answer controls
- `src/descriptives.py` - descriptive tables
- `data/labels.csv`, `data/label_loci.csv`, `data/section_pages.csv`,
  `data/summary.json`, `data/descriptives.json`,
  `data/shuffle_results.csv`, `data/shuffle_results.json`,
  `data/top_repeats.csv`, `data/self_test_output.txt`
