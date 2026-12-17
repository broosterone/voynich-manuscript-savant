# PRE-REGISTRATION - M2 template grammar

Written 2026-12-17 before any S_dep, position-NMI, h2 or hapax statistic was
computed for any generator in this workstream. Word-structure segmentation
(onset / stem / suffix inventory) and the ZL calibration targets (V = 7,022
types, 4,776 hapax types, 34,863 tokens on P-lines) were inspected beforehand:
they define the generator, they are not test statistics.

## Target

S_dep = Delta I(last glyph of w_i ; first glyph of w_{i+1}) over within-line
adjacent pairs, permutation-corrected with 999 within-line shuffles of the
second member (E1/G3 definition; vstats.mi_pairs + delta_mi). Reference value on
full ZL: **0.180 bits** (E1).

## Primary hypothesis

H1: a slot-template grammar (onset + stem + suffix drawn from distributions
estimated on ZL, words independent, token/type economy calibrated to ZL)
reproduces S_dep within **0.02 bits** of 0.180.

Pre-registered decision rule (from the task): H1 counts as a MECHANISM if and
only if |mean S_dep over replicates - 0.180| <= 0.02 bits. Otherwise NOT A
MECHANISM. The same rule is applied to every variant, with the variant name
reported.

## Generators (all words independent unless stated)

- **UNI (control, must give 0):** words i.i.d. from the ZL unigram.
- **TPL-MARG (primary):** onset, stem, suffix drawn independently from their ZL
  marginals; stem inventory and Zipf exponent calibrated so that 38,718 tokens
  give V ~ 7,000 and hapax share ~ 0.68.
- **TPL-COND:** template (onset, suffix) drawn from the ZL joint, stem from the
  template-conditioned ZL stem distribution (Zipf-calibrated). Same economy
  targets.
- **TPL-POS:** TPL-COND with position-specific (first / middle / last) template
  distributions (G3-style position null).
- **TPL-CHAIN (ceiling, not a mechanism claim):** first-order Markov chain over
  templates (onset, suffix), stem independent. Quantifies how much of S_dep is
  carried by template-class adjacency; it uses the observed transition matrix,
  so it is a ceiling, not evidence.
- **COPY (positive control):** UNI with probability 0.1 copy of the previous
  word. The pipeline must detect it (expected S_dep clearly > 0.02).

Line lengths: ZL P-line lengths cycled until 38,718 tokens. Seeds 20261216+r.

## Secondary descriptive statistics (no decision rule attached)

For each generator and for ZL: position NMI (B6 suffix classes x first/middle/
last, NMI = I/H(suffix)), h2 = H(g_{i+1}|g_i), hapax share, V, H_word.

## Expected direction (stated before results)

Independent template grammars generate adjacent words independently, so their
S_dep is expected to be ~0 (like UNI). The pre-registered possibility that a
template grammar reaches 0.18 is therefore expected to FAIL; the informative
outcome is the size of the margin and whether TPL-CHAIN shows the anomaly is
entirely an inter-word transition effect.
