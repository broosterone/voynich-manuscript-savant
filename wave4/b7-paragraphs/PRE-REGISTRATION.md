# PRE-REGISTRATION - B7 paragraph structure

Workstream B7 of the Voynich assault. Written 2026-12-16, before any word-level
paragraph statistic was computed. At the time of writing, only file structure had
been inspected: locus-code inventories, paragraph-mark counts, the line-break
check below, and the availability of the Latin control texts. No word
distribution, no initial/final word list and no length statistic of paragraphs
has been computed yet.

## Data (fixed)

- Voynich: shared read-only `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-,
  md5 1b9c653b4194b6841cb2f010558de1c8) and `IT2a-n.txt` (EVA-T,
  md5 0e7b3a6a3053c7d35a52feed8ff103de). ZL is the primary transcription, IT the
  replication transcription.
- Latin controls, downloaded from Project Gutenberg (plain text):
  - primary: Caesar, *De Bello Gallico* I-IV, ebook #218
    (`data/caesar_gallic_wars_latin.txt`, md5 decf29b36e813dd1dd592ff2a02df3bf);
  - robustness: Caesar, *De Bello Gallico* V-VIII, ebook #18837
    (`data/caesar_gallic_wars_V-VIII_latin.txt`, md5 822bbe7d6d6dc223d198dca0297e78f9).

## Definition of a paragraph (fixed)

IVTFF 2.0, section 6.9: paragraphs are marked by `<%>` at the start of the first
line and `<$>` at the end of the last line, in alternating pairs. In both files
the pairs alternate perfectly (740 pairs in ZL, 772 in IT), all marks are
line-initial/line-final, and no paragraph crosses a page. Paragraphs are defined
by these marks. The IVTFF meta prefixes (`@`, `*`, `+`, `=`) are **not** used
for segmentation: e.g. 461 of the 740 ZL paragraph starts carry `+P0`.
Only lines whose locus type is P (P0, P1, Pb, Pc, Pr, Pt) contribute words; the
few label lines interleaved inside spans (6 spans in ZL, 5 in IT, mostly f49v)
are skipped. Lines outside any span are excluded (13 P-type lines in ZL, 0 in
IT).

## Tokens (fixed)

- IVTFF parsing with the project parser (`src/ivtff.py`, adapted from
  wave1/b1-corpus): `[a:b]` takes the first option, `{...}` is expanded
  inline, `@NNN;` becomes `@NNN`, `<%>`/`<$>` are removed, `.` and `,` and
  `<->`/`<~>` separate words.
- A token is **clean** if, after lowercasing, it matches `^[a-z]+$`. Tokens with
  `?`, `@`, digits or apostrophes are dropped but their slot counts when
  identifying "the first clean token".
- Line breaks are word boundaries. Check done before this registration: for
  adjacent P lines, the concatenation last+first token is a known type 73/4128
  times, against a random-pairing null of 67.5 (1000 draws, max 94). Treating
  line ends as continuation would therefore not be supported.

## Samples (fixed)

For a paragraph: `words` = clean tokens of its P lines in order.
- `initial` = words[0]; `final` = words[-1]; `rest` = words[1:-1].
- `cont_init` = first clean token of every line that is not the first line of
  its paragraph.
- `nonfinal_finals` = last clean token of every line that is not the last line
  of its paragraph.
Paragraphs/lines without a clean token are skipped in the relevant sample.

## Confirmatory statistics (fixed)

All are computed on ZL first, then repeated identically on IT.

- **S1 (initial-word concentration, line-controlled)**: total variation
  distance TVD(p(initial), p(cont_init)), where p are relative type frequencies
  over the union of types (TVD = 0.5 * sum |p - q|).
- **S2 (gallows enrichment)**: gallows = first letter in {p, t, k, f}. 2x2 table
  gallows/other x initial/cont_init; odds ratio OR = ad/bc (Haldane 0.5 added to
  all cells if any cell is 0).
- **S3 (final-word concentration, line-controlled)**: TVD(p(final),
  p(nonfinal_finals)).
- **S4 (initial/final vocabulary overlap)**: Jaccard index of the top-10
  initial word types and the top-10 final word types (ties broken by count,
  then alphabetically). Two-sided.

Secondary (reported, not in the confirmatory family): S1b = TVD(p(initial),
p(rest)) - the same measure without the line control, used for the Latin
comparison; first-letter TVD(initial, cont_init); top-15 initial and final
words with enrichment ratios against all-word frequencies.

## Null model: boundary shuffle preserving line lengths (fixed)

Within each page separately, keep the exact sequence of P lines inside spans
with their exact word lists and the observed number of paragraphs k. Draw k-1
cut points uniformly without replacement among the n-1 gaps between the n
lines (uniform random composition into k non-empty blocks). This preserves
page, line order, line lengths (words per line), word order inside lines, the
unigram distribution, and k; it destroys only the placement of paragraph
boundaries.

- B = 1000 shuffles, seed 20261216 (numpy PCG64).
- Empirical one-sided p = (1 + #{null >= observed}) / (1 + B) for S1, S2
  (greater), S3 (greater), S4 (two-sided: 2*min(p_low, p_high), capped at 1).
- Secondary null (reported for S1 only): length-matched shuffle - same as above
  but with the observed multiset of paragraph lengths (in lines) randomly
  permuted across the page's blocks.

## Decision rules (fixed)

- Effect thresholds: S1 or S3 >= 0.10; OR >= 1.5 or <= 0.67; S4 outside the
  central 95% of its null.
- A confirmatory test is *significant* if its permutation p <= 0.01 and the
  effect threshold is met.
- Family of four tests per transcription; Holm correction at family alpha 0.05
  is additionally required for a *confirmed claim* in ZL.
- Replication: the same statistic in IT must have p <= 0.05 (uncorrected) and
  the same direction. Claims are reported as "ZL only" otherwise.
- Kill criterion: if S1 < 0.05 in both transcriptions, the conclusion is
  "no paragraph-specific initial-word grammar beyond line-start effects" and
  that negative is the deliverable.

## Paragraph lengths (descriptive, fixed)

Per transcription: N paragraphs, mean/sd/CV/median/quartiles/max of lines and
words, fraction of 1-line and 2-line paragraphs. ZL vs IT agreement on
paragraphs matched by start locus: Spearman rho of word counts and mean
absolute difference. Latin comparison: paragraph word-count CV and the 1-2 line
share; "Latin-like" if CV is inside the central 95% of Latin subsample CVs
(1000 subsamples of the same number of paragraphs as the Voynich has).

## Latin control (fixed)

- Text between `*** START OF ...` and `*** END OF ...`.
- Paragraphs = blocks of consecutive non-empty lines separated by blank lines;
  blocks with fewer than 20 clean words are dropped (headings, page numbers).
- Lines = the physical lines of each block.
- Tokens: lowercase; NFKD then keep [a-z] (so a-e-o-u with diaeresis become
  plain, ae/oe ligatures expand); brackets, underscores, digits and punctuation
  are separators.
- Same statistics S1, S1b, S3 on Latin paragraphs (S2 gallows is Voynich-only;
  first-letter TVD is reported descriptively).
- Comparison rule: Latin subsamples are drawn without replacement as whole
  paragraphs until the cumulative clean-word count is closest to the Voynich
  clean-word count (matched +-5%), 1000 draws. Voynich is "Latin-like" if its
  value lies within the central 95% of that distribution, "higher" above the
  97.5th percentile, "lower" below the 2.5th.

## Section and language breakdown (descriptive)

Sections from page comments ($X=M pages are the zodiac): herbal,
pharmaceutical, astronomical/cosmological, biological, zodiac, text-only
(stars/recipes), other. Currier language A/B from the page comments. Reported
with N, mean lines/words per paragraph, S1 and its null mean per section; no
significance claims in this breakdown.

## Reporting

All numbers are written to `data/` (CSV/JSON) and `REPORT.md`; the code is in
`src/`. Negative results are reported with the same detail as positive ones.


## Amendment 1 (2026-12-16, before any Latin statistic was computed)

Corpus sizes were measured while preparing the Latin control, before computing any
statistic on them:
- #218 Caesar I-IV: 209 paragraphs, 20,252 clean words - fewer words than the
  Voynich target (34,767 / 34,411) and fewer paragraphs than the Voynich has (740).
- #18837 Caesar V-VIII: 250 paragraphs, 30,853 clean words.
- #33849 Augustine, Confessiones (Latin edition with the editor's preface and
  notes): 1,105 paragraphs, 120,994 clean words.

Consequences, fixed now:
- The word-matched Latin comparison uses the **pooled Caesar corpus** (#218 +
  #18837: 459 paragraphs, 51,105 words). #218 alone is still reported
  descriptively but cannot be word-matched.
- **Confessiones** is added as a second Latin corpus (different author and era)
  with the same procedure.
- The paragraph-length CV is read from the same word-matched subsamples
  (a 740-paragraph subsample is impossible for the Caesar corpus).
