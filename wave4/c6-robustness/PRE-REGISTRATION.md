# C6 robustness - PRE-REGISTRATION

Written 2026-12-16 before any of the three robustness statistics was computed.
Workstream C6 of the Voynich assault. Folder wave4/c6-robustness/.

## Scope

Recompute the three strongest text findings of waves 2-3 on the three complete
transcriptions (ZL EVA-, IT EVA-T, GC v101) and test them against order
permutations: random page order for section profiles, line shuffling for the
line-based findings.

The three findings and the numbers they must reproduce:

| id | finding | source | ZL result | IT result |
|---|---|---|---|---|
| F1 | line-end register effect: suffix class x position association | B6 (wave2) | Cramer V = 0.1127, NMI = 0.0117, N = 33,243 | V = 0.1214, NMI = 0.0134 |
| F2 | within-line word dependency: last glyph of word i vs first glyph of word i+1 | E1 (wave2) | Delta = 0.1800 bits | Delta = 0.1658 bits |
| F3 | section vocabulary profiles: section-specific words | B5 (wave3) | 205 BH-significant words, 834 tested | 188 significant, 705 tested |

## Data and normalisation (fixed now)

- Sources: shared read-only ZL3b-n.txt, IT2a-n.txt, GC2a-n.txt (md5 of ZL
  1b9c653b..., IT 0e7b3a6a..., GC 0f61fb8a...).
- IVTFF 2.0 parser from wave1/b1-corpus. Word spaces: . , <-> <~>.
- Only P-type loci (meta starts with P) enter F1; all text loci enter F2 and F3
  (F3 uses the B5 page map, fRos included where present).
- Alphabet-clean token = no '?', no '@NNN' high-ascii reference, every char in
  that transcription's inventory. ZL/IT lowercased; GC keeps case (v101 case is
  significant).
- Glyph units: EVA greedy longest match over cth ckh cph cfh ch sh for ZL and IT;
  for GC, single v101 characters (native) or the mapped EVA string (mapped).

## v101 mapping (data preparation, not a finding test)

No textual v101-EVA equivalence table is published: the voynich.nu tables are
images only. The mapping is therefore learned from the parallel text itself:
token pairs on loci with equal clean token counts and >= 3 occurrences are
aligned with a merge-aware monotone alignment (one v101 char may consume 0-3
EVA glyphs), and the dominant correspondence per v101 char is tabulated with
support counts. Validation: convert GC tokens to EVA and compare with ZL on the
same loci (mean token Dice); the ZL-IT comparison on the same measure is the
reference ceiling. Mapping entries with support < 60% of the char's alignments
are flagged ambiguous and their GC effect is reported as uncertain.

## F1 - line-end register (replication rules, as in B6)

Suffix classes, longest match first: -edy, -dy, -aiin, -ey, -ol, -ar, -al, -or,
-in, else other. Positions first, second, middle (3..n-2), penultimate, last.
Lines with n >= 5 tokens. Cramer V = sqrt(chi2/(N*min(r-1,c-1))); NMI =
I(suffix; position)/H(suffix). Shuffle control: 1,000 word-order permutations
within the corpus keeping line lengths.

- Replicates in a transcription if V >= 0.10 AND V > max(1,000 shuffles).
- Line-order permutation (robustness): permute the order of lines, recompute.
  Because the statistic is line-local this must be invariant; pass iff
  |V_perm - V_obs| <= 1e-12.
- Destructive control (must NOT survive): shuffle words within each line;
  the effect must collapse below V = 0.02.
- Robust iff IT replicates at the same threshold and the line-order check passes.

## F2 - within-line dependency (replication rules, as in E1)

S_dep: for adjacent word pairs in a line, A = last glyph of w_i, B = first glyph
of w_{i+1}; Delta = I_obs - mean(I_perm), 999 within-line permutations of B.
Controls: Latin prose (Gutenberg #218) and Naibbe ciphertext as prepared in
wave2/e1-bounds/data (same files, same glyph filter). MDE for a difference at
this size was 0.005 bits (E1).

- Replicates in a transcription if Delta >= 0.10 bits AND Delta >= 5 x
  Delta_Latin (0.032 x 5 = 0.16 is too strict; the rule is Delta >= 0.10 and
  Delta > Delta_Latin + 0.05).
- Line-order permutation: invariant check, pass iff |Delta_perm - Delta_obs|
  <= 0.005 bits (MDE).
- Destructive control: shuffle words within lines; Delta must fall <= 0.01 bits.
- Robust iff IT replicates at the same threshold and the line-order check passes.

## F3 - section vocabulary (replication rules, as in B5)

Six sections from the B5 page map S1 (herbal, astronomical, cosmological,
biological, pharmaceutical, recipes); text-only pages excluded. Monroe
informative-Dirichlet log-odds z (a0 = 1000), tested pairs c_w >= 25 and
y_sw >= 5, page-shuffle null 1,000 permutations, significant iff p < 0.01 AND
|z| >= 3 AND BH q < 0.05 within section.

- Replicates in IT if Spearman(delta_ZL, delta_IT) >= 0.7 per section (B5
  reported 0.879-0.989) AND no sign reversal among the tested top-10 words.
- Random page order permutation: 1,000 permutations of section labels across
  pages (page token vectors fixed). Survives iff the observed total number of
  significant words is above the maximum of the permutation distribution at
  the same threshold (equivalently the observed p<0.01 fraction is above its
  99th percentile). A second variant keeps section page counts fixed.
- Robust iff IT replicates and the page-order permutation is passed.

GC enters each finding as a third transcription with its own replication rule
(same thresholds); its result is reported as replicated / not replicated /
uncertain, never merged into the ZL-IT verdict.

## Honest-negative clause

If a finding fails any pre-registered rule, the REPORT says so in the first
sentence about it, with the number, and the finding is downgraded to
'not robust' or 'partially robust' exactly as the rules dictate.
