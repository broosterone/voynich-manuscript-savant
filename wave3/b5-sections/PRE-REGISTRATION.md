# Pre-registration - B5 section vocabulary profiles

Written 2026-12-16 before any per-section word frequency was computed.

## Question

Which words are over-represented in each of the six conventional sections of the Voynich
manuscript, and are the same words section-specific in the second transcription (IT)?
No meaning is assigned to any word.

## Data

- ZL: `tmp/voynich-2026-12-16/ZL3b-n.txt` (Zandbergen-Landini, EVA-), read-only.
- IT: `tmp/voynich-2026-12-16/IT2a-n.txt` (Takahashi, EVA-T), read-only.
- Parsed with the IVTFF 2.0 parser reused from wave1/b1-corpus (word spaces `.` `,`
  `<->` `<~>`; first bracket option; ligatures expanded; comments removed).

## Tokens

A token is one parsed word. Tokens are lowercased and kept only if they match
`^[a-z]+$`. Tokens containing `?`, `@NNN` high-ascii references or apostrophes are
dropped (ZL: 403 of 39,026 = 1.0%; IT: 160 of 37,919 = 0.4%). No stemming, no
cross-transcription mapping.

## Section assignment

Primary map S1: per-page section labels found in the ZL file comments, which follow
the illustration classification used on voynich.nu. Collapse rules: `text only / stars`
-> recipes; `text only` -> excluded; otherwise herbal, astronomical (zodiac included),
cosmological, biological (balneological), pharmaceutical. Unlabelled pages:
f71-f73 -> astronomical (zodiac series), f99v -> pharmaceutical, fRos -> cosmological,
f116v -> excluded (text only). The 8 text-only pages are excluded from the six-section
analysis and reported separately.

Sensitivity map S2: contiguous folio ranges - f1-f66 herbal, f67-f73 astronomical,
f75-f84 biological, f85-f86 cosmological, f87-f102 pharmaceutical, f103-f116 recipes
(fRos cosmological).

## Statistic

For section s and word w (count y in s, corpus count c, N corpus tokens, n_s tokens in s):

- Informative Dirichlet prior (Monroe et al. 2008): alpha_w = a0 * (c_w + 0.5) / (N + 0.5 V),
  with a0 = 1000 and V the number of word types.
- delta = log((y + alpha)/(n_s - y + a0 - alpha)) - log((c - y + alpha)/(N - n_s - (c - y) + a0 - alpha)).
- z = delta / sqrt(1/(y + alpha) + 1/(c - y + alpha)).
- Tested pairs: c_w >= 25 and y_sw >= 5.

## Permutation null

- Shuffle the section label across pages (page token vectors fixed, section page sizes fixed),
  1000 permutations, seed 20261216.
- p_perm = (1 + #{|z_perm| >= |z_obs|}) / (1 + B), two-sided.
- Significant: p_perm < 0.01 AND |z| >= 3 AND Benjamini-Hochberg q < 0.05 within the section
  (over tested words).
- Ranking for display: by delta.

## IT replication

For each word significant in ZL in section s: exact string match in IT (same section).
Report n found, sign agreement of delta, fraction with IT q < 0.05 in the same direction
("replicated"), and Spearman correlation of delta over all shared tested words per section.

## Controls and sensitivity

- The permutation null is itself the negative control: under it, the expected number of
  significant words is <= 0.05 x tested per section.
- Prior sensitivity: a0 = 100 and a0 = 10000; report top-10 overlap, no threshold change.
- Section-map sensitivity: repeat with S2.

## Reporting rules

All six sections are reported, including null results. Tables give counts, delta, z,
p_perm and q. Limitations (language/hand confounds, label register, transcription
differences, section imbalance) are stated in REPORT.md.
