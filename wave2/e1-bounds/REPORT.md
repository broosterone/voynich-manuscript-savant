# E1 bounds - REPORT

Workstream E1 (statistical bounds), wave 2, Voynich assault, 2026-12-16.
Folder: `wave2/e1-bounds/`. Pre-registration: `PRE-REGISTRATION.md` (registered before any corpus statistic was computed; MDE appended before measurement).

## Question

The wave-1 literature workstream left two residual anomalies that no tested generator reproduced: **edge-glyph coupling** (B17: "edge-glyph coupling 0.2 bits") and **within-line end-to-start word dependency** (Tessio22 C2: "a line behaves like a verse"). This workstream asks three things:

1. Can each anomaly be formalised as a precise, estimable statistic?
2. What effect size is detectable with ~38,000 words at alpha = 0.01 and 80% power?
3. Do the candidate production models - a homophonic cipher (Naibbe), a self-citation generator (Timm/Schinner-style), natural language (Latin prose) - and the two Voynich transcriptions (ZL, IT) fall inside or outside those bounds?

## Data

Read-only sources: `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-), `IT2a-n.txt` (EVA-T); parsed token lists from `wave1/b1-corpus/data/tokens_{zl,it}.jsonl`. Latin: Project Gutenberg #218 (Caesar, Latin), `wave1/c1-naibbe/data/pg218_raw.txt`, cleaned to letters. Naibbe: `wave1/c1-naibbe/src/naibbe.py` + published glyph tables. All generated files are in this folder.

| corpus | source | words | lines | glyph types | words >= 3 glyphs | adjacent pairs |
|---|---|---|---|---|---|---|
| ZL | ZL3b-n.txt, EVA- | 38,718 | 5,352 | 32 | 34,073 | 33,366 |
| IT | IT2a-n.txt, EVA-T | 37,759 | 5,193 | 28 | 33,918 | 32,566 |
| NAIBBE | Naibbe ciphertext of the Latin | 81,395 | 2,152 | 23 | 76,521 | 79,243 |
| TIMM | Timm/Schinner-style self-citation | 38,000 | 5,282 | 26 | 33,589 | 32,718 |
| LATIN | Gutenberg #218 Latin prose | 20,547 | 2,152 | 25 | 17,657 | 18,395 |

Word counts are after the pre-registered glyph filter (tokens containing `@ ? < >` or digits dropped; ZL kept 99.2%, IT 99.6%). GC2a (v101) is not in the table: under the pre-registered EVA glyph rule its digit-bearing tokens are dropped (only 11,279 of ~40,701 words survive), so it is not comparable and was not analysed. The Latin and Naibbe corpora share the same underlying text (Naibbe is its encryption), so they are not statistically independent.

Naibbe run: 20,547 Latin words -> 81,395 EVA tokens (39,436 unigrams, 41,959 bigrams), 3,583 ambiguity retries, 0 failed lines, round trip exact.

## Method

Full definitions are in `PRE-REGISTRATION.md`; the essentials:

**Glyphs.** EVA glyph units by greedy longest match (`cth ckh cph cfh ch sh`, else single characters), lowercased.

**S_edge (edge-glyph coupling).** For every word with >= 3 glyphs, F = first glyph, L = last glyph, b = length bucket (3,4,5,6,7,8+). The statistic is the conditional mutual information `I(F; L | b) = sum_b p(b) I(F; L | b)`, plug-in estimate in bits. Effect `Delta_edge = I_obs - mean(I_perm)`, permutations shuffle L within length buckets (999 permutations). This is my operationalisation of B17's "edge-glyph coupling"; B17's exact estimator is not published in the summary I had, so the number is not directly comparable.

**S_dep (within-line word dependency).** For each adjacent word pair (w_i, w_{i+1}) in a line, A = last glyph of w_i, B = first glyph of w_{i+1}; statistic `I(A; B)`, plug-in bits. Effect `Delta_dep = I_obs - mean(I_perm)`, permutations shuffle B within each line (999 permutations, preserving each line's word multiset).

Both effects subtract the plug-in bias estimated by permutation, so they are comparable across corpora of different sizes. Secondary: normalised coupling `Delta / min(H)`, and a line-level bootstrap 99% CI (1,000 resamples).

**Power.** 38,000 words, ZL marginals and line structure, alpha = 0.01 one-sided, target power 0.80. Coupling injected as `q(y|x) = (1-lambda) p(y) + lambda 1{y=x}`; lambda solved for each target MI. The critical value is the 99th percentile of Delta over 2,000 null replicates (49 permutations each); power is the fraction of 200 alternative replicates above it.

**Generators.** Naibbe = the published cipher implementation, seed 20261216. TIMM = `src/timm_schinner.py`, a documented caricature of the self-citation idea (copy recent word 0.55, mutate previous 0.30, new syllable word 0.15, ZL line lengths, gallows decoration), not the authors' code. Latin = raw prose, no stopword removal.

## Results

### 1. Detectable effect size at 38,000 words

| statistic | alpha=0.01 critical Delta | null SD of Delta | power at 0.005 bits | registered MDE |
|---|---|---|---|---|
| S_edge | 0.00237 bits | 0.00105 | 0.855 | **<= 0.005 bits** |
| S_dep | 0.00146 bits | 0.00059 | 0.885 | **<= 0.005 bits** |

Power reaches 1.00 at 0.01 bits for both statistics. At 38k words, an injected coupling of 0.005 bits is detected with ~85-89% power; the exact MDE below 0.005 was not refined (pre-registered grid). For a *difference between two corpora* the practical scale is larger, of order 0.01 bits.

### 2. Statistic x corpus (full size; Delta in bits, p from 999 permutations, norm = Delta/min(H), CI99 = line bootstrap)

| corpus | words | edge n | edge Delta | p | norm | CI99 | dep n | dep Delta | p | norm | CI99 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ZL | 38,718 | 34,073 | 0.2400 | 0.001 | 0.099 | [0.2464, 0.2711] | 33,366 | 0.1800 | 0.001 | 0.073 | [0.1754, 0.1980] |
| IT | 37,759 | 33,918 | 0.2347 | 0.001 | 0.098 | [0.2406, 0.2650] | 32,566 | 0.1658 | 0.001 | 0.069 | [0.1600, 0.1813] |
| NAIBBE | 81,395 | 76,521 | 0.2793 | 0.001 | 0.112 | [0.2774, 0.2941] | 79,243 | 0.0043 | 0.001 | 0.002 | [0.0048, 0.0073] |
| TIMM | 38,000 | 33,589 | 0.2040 | 0.001 | 0.060 | [0.2355, 0.2633] | 32,718 | 0.0055 | 0.001 | 0.002 | [0.0115, 0.0195] |
| LATIN | 20,547 | 17,657 | 0.5802 | 0.001 | 0.189 | [0.5835, 0.6296] | 18,395 | 0.0318 | 0.001 | 0.010 | [0.0338, 0.0504] |

All p-values are the 999-permutation floor (0.001): every corpus has non-zero coupling of both kinds. Magnitude, not significance, carries the information. Raw MI and permutation null mean, e.g.: ZL edge 0.2707/0.0307, ZL dep 0.2048/0.0248; Naibbe dep 0.0063/0.0020; Latin dep 0.0530/0.0212.

### 3. Equal-size control (first 20,000 words)

| corpus | words | edge Delta | dep Delta |
|---|---|---|---|
| ZL | 20,007 | 0.2393 | 0.1629 |
| IT | 20,009 | 0.2326 | 0.1460 |
| NAIBBE | 20,006 | 0.2772 | 0.0043 |
| TIMM | 20,003 | 0.2813 | 0.0089 |
| LATIN | 20,005 | 0.5806 | 0.0308 |

The ranking is unchanged. TIMM's edge estimate is unstable across samples (0.204 full vs 0.281 truncated); its dep estimate is stable and near zero. ZL and IT stay 5x above Latin and 15-40x above the generators on dep.

### 4. Post-hoc line-length-matched sensitivity

Re-splitting every corpus into ZL-like line lengths (same seeded length sequence) removes the objection that Voynich lines and Gutenberg lines are different units:

| corpus | edge Delta | dep Delta |
|---|---|---|
| ZL | 0.2400 | 0.1567 |
| IT | 0.2347 | 0.1422 |
| NAIBBE | 0.2793 | 0.0029 |
| TIMM | 0.2040 | 0.0055 |
| LATIN | 0.5802 | 0.0291 |

The conclusions do not change. ZL's dep drops from 0.180 to 0.157 (part of its dependency is carried by the actual manuscript line breaks), but it remains ~5x Latin and ~30-50x the generators.

### 5. Pre-registered decision rules (approximate 99% CIs for differences, independent percentile half-widths in quadrature)

| comparison | statistic | difference ZL - C | approx. 99% CI | rule 3 |
|---|---|---|---|---|
| ZL - IT | edge | +0.0054 | [-0.012, +0.023] | not distinguished |
| ZL - IT | dep | +0.0142 | [-0.001, +0.030] | not distinguished |
| ZL - NAIBBE | edge | -0.0392 | [-0.054, -0.024] | distinguished (ZL lower) |
| ZL - NAIBBE | dep | +0.1757 | [+0.164, +0.187] | distinguished (ZL higher) |
| ZL - TIMM | edge | +0.0360 | [+0.017, +0.055] | distinguished (ZL higher) |
| ZL - TIMM | dep | +0.1745 | [+0.163, +0.187] | distinguished (ZL higher) |
| ZL - LATIN | edge | -0.3401 | [-0.366, -0.314] | distinguished (ZL lower) |
| ZL - LATIN | dep | +0.1481 | [+0.134, +0.162] | distinguished (ZL higher) |

**H_edge (ZL edge coupling exceeds Latin and Naibbe): refuted.** Both predicted inequalities are reversed: Latin has 2.4x ZL's edge coupling, and Naibbe slightly more than ZL. Edge coupling is a generic property of every corpus tested, strongest in natural language.

**H_dep (ZL within-line dependency exceeds Latin and Naibbe): supported.** ZL is 5.7x Latin, 42x Naibbe and 33x the Timm-style generator, and every gap is far above the MDE with a difference CI excluding zero. IT replicates ZL and is not distinguishable from it.

By the strict pre-registered rule 2 (|Delta_C - Delta_ZL| <= MDE = 0.005 bits) no corpus "reproduces" either ZL effect. That strict verdict hides the qualitative split: edge coupling is of the same order in all corpora (0.20-0.58 bits), while dep splits the corpora into two groups - Voynich 0.16-0.18 bits versus everything else <= 0.032 bits.

## What cannot be distinguished at this corpus size

- **Effects below ~0.005 bits** cannot be distinguished from zero at 80% power (alpha = 0.01), and **differences between corpora below ~0.01 bits** are not reliably distinguishable once estimation noise is included. Any proposed mechanism whose predicted signature is smaller than that is untestable here.
- **Naibbe and the Timm-style generator are indistinguishable on within-line dependency** (0.0043 vs 0.0055 bits, difference 0.0012 << MDE), and both are indistinguishable from zero at this scale. They differ on edge coupling (0.279 vs 0.204, distinguishable).
- **ZL and IT are not distinguished** by either statistic (differences 0.005 and 0.014 bits, CIs include zero). The two transcription systems agree closely enough that this analysis cannot separate them - which also means it cannot use them to adjudicate glyph-level questions.
- **The dep statistic alone cannot say *why* ZL's word order is dependent.** It rejects the null that adjacent words are exchangeable within a line, but it does not separate semantic syntax, verse-like line grammar, position classes, or a copying artefact. The line-length-matched control shows the effect is not an artefact of line length, but a positional-grammar mechanism would produce it too.
- **The edge statistic cannot serve as a Voynich discriminator at all** - not because of power, but because Latin and Naibbe exceed ZL, so the anomaly direction is wrong.

## Limitations

- The two statistics are this workstream's operationalisations; B17's and Tessio22's exact estimators are not reimplemented, so the numeric values (e.g. my dep 0.180 vs Tessio22's reported 0.039 raw / 0.083 merged-sign scale) are not directly comparable - only the ranking across corpora is.
- The line-level bootstrap 99% CIs are biased upward for MI: resampling with replacement duplicates words, which inflates dependence. This is visible as CI centers above the point estimates (e.g. TIMM edge 0.2588 vs 0.2040). Point estimates are primary; the difference CIs in the table above are approximations built from those biased half-widths.
- The Timm/Schinner-style corpus is a documented caricature, not the authors' algorithm; the near-zero dep result is a property of this implementation, not a verdict on the published model.
- The Latin corpus (20,547 words) is smaller than ZL and its line breaks are typographic, not semantic; the rewrap sensitivity addresses the second point, not the first.
- The Naibbe corpus is the encryption of the same Latin text, so Latin and Naibbe are not independent samples; the Naibbe corpus is also 2x larger in words, which the bias correction handles but which leaves different variance.
- Alpha and power were simulated for ZL-like marginals only; other corpora have different alphabets and null SDs, so their MDEs differ somewhat.
- IT uses a different glyph alphabet (EVA-T); equal Delta in bits does not prove equal underlying structure.
- GC was not analysed (v101 alphabet incompatible with the pre-registered EVA glyph rule).

## Next test

1. Replace the summary-statistic comparison with a **positional model**: fit `P(glyph | position class, previous word edge)` per line and test whether the end-to-start dependency survives conditioning on line position (first/middle/last word). This separates verse grammar from genuine word-to-word linkage.
2. Build an **explicit same-line-copy generator** (word i+1 derived from word i with a fixed edit rate) and calibrate the edit rate needed to reach ZL's 0.18 bits; compare its other statistics (hapax rate, vocabulary growth) with ZL.
3. Repeat the dep test on **Currier A and B separately** and on paragraphs vs labels, to see whether the dependency is uniform or carried by a subset.
4. Run the same statistics on a **sentence-unit Latin control** (not typographic lines) and on a **verse corpus** (e.g. Latin hexameter) - if verse structure alone reaches 0.18 bits, the anomaly dissolves.

## Reproduction

```bash
cd wave2/e1-bounds
python3 src/power.py --tokens ../../wave1/b1-corpus/data/tokens_zl.jsonl --n-words 38000 --seed 20261216 \
    --n-null 2000 --n-power 200 --n-perm-null 49 --n-perm-power 19 --out data/power.json
bash src/run_all.sh        # data/results_{ZL,IT,NAIBBE,TIMM,LATIN}.json
bash src/run_rewrap.sh     # data/rewrap_*.json (post-hoc sensitivity)
python3 src/assemble.py
```

Files: `PRE-REGISTRATION.md`, `REPORT.md`; `src/vstats.py` (statistics), `src/power.py`, `src/run_corpora.py`, `src/timm_schinner.py`, `src/assemble.py`; `data/` (corpus files, power.json, results_*.json, rewrap_*.json, corpus_shapes.json, logs).
