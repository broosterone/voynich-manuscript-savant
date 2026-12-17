# Pre-registration - B3 label repetition versus chance

Written 2026-12-16, before any repeat statistic was computed.

## Question

Are repeated labels (the same label text on more than one page) more
common than expected from the overall token-frequency distribution
alone? In other words: is there evidence that labels are reused
systematically (e.g. for the same depicted object), beyond the fact
that some label strings are frequent everywhere?

## Data

- ZL: `ZL3b-n.txt` (Zandbergen-Landini, IVTFF Eva- 2.0, version 3b)
- IT: `IT2a-n.txt` (Takahashi, IVTFF EvaT 2.0, version 2a)
- Unit: a label token from any locus of text type `L` (`@L*`, `+L*`,
  `*L*`, `=L*`), split on '.' and ','.
- Tokens containing '?' are kept verbatim (including the '?'), so an
  uncertain reading cannot spuriously match a certain one.
- Primary analysis: all label tokens, no exclusions.

## Statistic (primary)

R = number of distinct token types that occur on at least two
*distinct pages*. Repeated occurrences on the same page count once.

Secondary statistic: E = sum over token types of max(0, pages(type) - 1),
i.e. the total number of repeat-pages beyond the first.

## Null model

Shuffle the pooled multiset of label tokens uniformly at random across
all page slots, keeping each page's number of label tokens fixed
(page sizes preserved; pages without labels stay empty). This destroys
any association between a label and a page while preserving the global
token frequencies and the per-page label density.

## Test

- 10,000 permutations, fixed seed 20261216.
- One-sided p = (1 + #{permuted statistic >= observed}) / (1 + 10000).
- Run separately for ZL and IT.

## Thresholds (pre-registered)

- Per-transcription significance: alpha = 0.05.
- A positive *claim* requires p < 0.025 in **both** ZL and IT
  (Bonferroni correction over the two transcriptions, per the project
  rule that a claim needs a second-transcription replication).
- If only one transcription reaches significance: report as
  "suggestive, not a claim".

## Pre-declared sensitivities (exploratory, no separate claim)

- S1: multi-character tokens only (drop single-character labels, which
  come largely from key-like sequences on f49v/f57v/f69r).
- S2: tokens without '?' only.
- S3: within-section shuffle (same null, but restricted to pages of
  one conventional section; page sizes preserved inside each section).
- S4: statistic E.

## Decision rules

- Report the observed statistic, the null mean and the 2.5/97.5
  percentiles, and the exact p-value for every run.
- If the observed value is at or below the null mean, report a
  negative result plainly.
- Negative results are deliverables; no post-hoc change of the
  statistic, token set or threshold after seeing results.

## Section assignment

Sections follow the conventional voynich.nu / Wikipedia description:
herbal f1r-f66v, astronomical f67r-f73v, balneological f75r-f84v,
cosmological f85r-f86v, pharmaceutical f87r-f102v, text/recipes
f103r-f116v. The in-file section comments are recorded alongside and
used only as a sensitivity check (they disagree at boundary pages:
f57v is commented "cosmological" inside the herbal range, f87r is
commented "herbal" inside the pharmaceutical range).
