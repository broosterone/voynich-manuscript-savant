# E1 bounds - PRE-REGISTRATION

Workstream E1 (statistical bounds), wave 2, Voynich assault. Registered 2026-12-16 13:25 Europe/Ljubljana, before any statistic was computed on a real corpus (Voynich, Latin, Naibbe or generator). Implementation and power simulations may follow this file; the MDE values are filled in from the power simulation (synthetic data only) and timestamped in the Registration log.

## Question

With ~38,000 Voynich words, which effect sizes can be detected at alpha = 0.01 with 80% power for the two residual anomalies reported in wave1/e2-lit - edge-glyph coupling and within-line word dependency - and do the candidate production models (homophonic cipher, self-citation generator, natural language) land inside or outside those bounds?

## Data

Primary real corpora (read-only):

- ZL: `tmp/voynich-2026-12-16/ZL3b-n.txt`, EVA-, parsed by wave1/b1-corpus (`data/tokens_zl.jsonl`). Primary analysis corpus.
- IT: `tmp/voynich-2026-12-16/IT2a-n.txt`, EVA-T (`data/tokens_it.jsonl`). Transcription-robustness replication, analysed in its own alphabet.
- GC: `tmp/voynich-2026-12-16/GC2a-n.txt`, v101 (`data/tokens_gc.jsonl`). Sensitivity only, not part of the primary table.

Synthetic / control corpora (generated in this workstream):

- NAIBBE: ciphertext produced by `wave1/c1-naibbe/src/naibbe.py` (Greshko's published tables, seed 20261216, 78-card deck, unambiguous mode) from Latin plaintext.
- TIMM: a Timm/Schinner-style self-citation text produced by `src/timm_schinner.py` (seed 20261216; documented in REPORT.md as a stylised reimplementation, not the authors' exact code).
- LATIN: Project Gutenberg #218 Latin prose (Caesar), `wave1/c1-naibbe/data/pg218_raw.txt`, letters only.
- SHUF-ZL control: ZL words permuted within each line (destroys within-line adjacency, preserves each line's word multiset and all within-word structure).

## Glyph tokenisation (fixed before analysis)

A word is a sequence of EVA glyphs obtained by greedy longest match against the multi-character EVA glyphs `cth, ckh, cph, cfh, ch, sh` (longest first), all other characters single glyphs, lowercased. Words containing `@` (high-ASCII references), digits, `?` (unreadable) or `<`/`>` are dropped from the primary analysis; the dropped fraction is reported. No glyph is merged or renamed across transcription systems in the primary analysis.

## Statistic 1: edge-glyph coupling (S_edge)

Operationalisation of B17's "edge-glyph coupling". For every word with at least 3 glyphs, let F = first glyph and L = last glyph, and let b = length bucket (3, 4, 5, 6, 7, 8+). The statistic is the conditional mutual information

    I_edge = sum_b p(b) * I(F; L | b)

estimated with the plug-in estimator from the corpus counts (base-2 log, bits).

Effect size: `Delta_edge = I_edge(observed) - mean(I_edge(permuted))`, where each permutation shuffles the L values among words within the same length bucket. This removes the upward bias of plug-in MI and all length/marginal effects. One-sided permutation p-value with 999 permutations: `p = (1 + #{perm >= observed}) / 1000`.

Secondary (reported, not used for decisions): normalised coupling `Delta_edge / min(H(F), H(L))` and a line-level bootstrap 99% CI (1,000 resamples of lines with replacement).

## Statistic 2: within-line word dependency (S_dep)

Operationalisation of the Tessio22 "end-to-start" measure. For every line with at least 2 words, for every adjacent pair (w_i, w_{i+1}) in that line, let A = last glyph of w_i and B = first glyph of w_{i+1}. The statistic is

    I_dep = I(A; B)

estimated with the plug-in estimator (bits).

Effect size: `Delta_dep = I_dep(observed) - mean(I_dep(permuted))`, where each permutation shuffles the B values among the pairs within each line (preserving line composition). One-sided permutation p-value with 999 permutations, same formula.

Secondary: normalised coupling `Delta_dep / min(H(A), H(B))` and line-level bootstrap 99% CI. As a robustness variant (secondary, not used for decisions), the same statistic is recomputed as conditional MI given the length buckets of the two words (3, 4, 5, 6, 7, 8+ each), i.e. `I(A; B | len(w_i), len(w_{i+1}))`, with the same within-line permutation null.

## Power analysis (simulation design)

Reference size: 38,000 words, ZL-like. alpha = 0.01 (one-sided), target power = 0.80.

- S_edge: word lengths drawn from the ZL length distribution (>=3 glyphs), F from the ZL first-glyph marginal, L from the mixture `q(L|F) = (1-lambda) p(L) + lambda * 1{L = F}`. lambda is solved numerically for each target Delta. Each replicate has the same number of words as ZL's >=3-glyph words scaled to 38,000 total words.
- S_dep: line lengths and word marginals from ZL; for each adjacent pair, A from the ZL last-glyph marginal, B from `q(B|A) = (1-lambda) p(B) + lambda * 1{B = A}`. Number of pairs equals that of a 38,000-word ZL-like text.
- For each statistic, the alpha = 0.01 critical value of Delta is the 99th percentile of Delta over 2,000 null replicates (lambda = 0). Power at each target is the fraction of 200 alternative replicates with Delta above that critical value.
- Target grid: 0.005, 0.01, 0.02, 0.05, 0.10, 0.20 bits. MDE = smallest grid target with power >= 0.80; if power at a target is between 0.5 and 0.9, the MDE is refined by linear interpolation in log(Delta) between adjacent grid points.
- Seeded (20261216); scripts in `src/`.

## Corpora generation (fixed before analysis)

- LATIN: Gutenberg #218 text, lowercase a-z only, whitespace tokens; no stopword removal.
- NAIBBE: the same Latin text (full #218) encrypted by `naibbe.py encrypt --seed 20261216`; output space-separated EVA tokens.
- TIMM: 38,000 words from `src/timm_schinner.py` with seed 20261216, line lengths from ZL, documented parameters (copy recent word 0.55, mutate previous 0.30, new syllable word 0.15).
- All synthetic corpora are generated after this file is registered.

## Hypotheses and decision rules

Pre-registered directional hypotheses (based on wave1/e2-lit):

- H_edge: ZL edge coupling exceeds LATIN and NAIBBE.
- H_dep: ZL within-line dependency exceeds LATIN and NAIBBE; TIMM may match ZL.

Classification rules, applied mechanically:

1. **Detectable**: an effect is "detectable at this corpus size" if its point estimate Delta exceeds the MDE for that statistic. Otherwise the result is "not distinguishable from zero at 38k words".
2. **Reproduced**: corpus C "reproduces" ZL's effect if `|Delta_C - Delta_ZL| <= MDE`.
3. **Distinguishable**: ZL and C are "distinguished" if the line-level bootstrap 99% CI of `Delta_ZL - Delta_C` excludes 0 **and** `|Delta_ZL - Delta_C| > MDE`. Otherwise "not distinguished at this corpus size".
4. **Directional support**: H is supported only if the sign is as predicted and rule 3 holds for both comparator corpora; if not, H is "not supported" and the MDE-limited alternative is reported.

No optional stopping, no dropping of corpora after seeing results, no redefinition of statistics. Deviations (if any) are logged below with reason and kept visible in REPORT.md.

## Equal-size comparability (registered before measurement)

Because the corpora differ in size (ZL 39,026 words; IT 37,919; Latin 23,597; Naibbe ciphertext larger than its Latin plaintext; TIMM 38,000), every corpus is also analysed after truncation to its first 20,000 words, taking whole lines in file order. The truncated analysis is reported next to the full-size analysis; decisions use the full-size primary corpus but classification rules 2-3 are also evaluated at the common size.

## Registration log

- 2026-12-16T13:25+01:00: definitions, glyph rules, power design and decision rules registered. No corpus statistic computed yet.
- 2026-12-16T13:50+01:00: added the pre-registered equal-size truncation rule (20,000 words) and the secondary length-controlled S_dep variant. Still no corpus statistic computed (only word/line counts).
- 2026-12-16T14:12+01:00: power simulation complete (data/power.json). alpha = 0.01 critical Delta: S_edge 0.00237 bits, S_dep 0.00146 bits. Power at the smallest grid target (0.005 bits): S_edge 0.855, S_dep 0.885. Registered MDE: S_edge <= 0.005 bits, S_dep <= 0.005 bits. Still no corpus statistic computed.
