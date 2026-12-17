# C5 Schwartz - REPORT

Workstream C5 (known-generator replication: the Schwartz 2026 writing procedure), wave 3, Voynich assault, 2026-12-16.
Folder: `wave3/c5-schwartz/`. Pre-registration: `PRE-REGISTRATION.md` (registered before any generated corpus existed
and before any outcome statistic was computed; one calibration-grid deviation is logged there).

## Question

Schwartz (2026, "How the Voynich Manuscript was written", self-archived preprint, AI-assisted, unreviewed; known here
only second-hand through VEILLE) proposes a keyless writing process: scribes **reuse their own words**, **copy a
recent word**, and **forge new words from letter habits**, and reports that it reproduces almost all of 22 statistics
of the two main hands while failing the word-to-word link. This workstream implements that procedure, calibrates it to
the Voynich token/type ratio and mean word length, and asks: **does it reproduce the residual anomalies left by wave 2
- within-line word dependency (S_dep) and edge-glyph coupling (S_edge) - and the vocabulary tail (hapax rate)?**

## Data

Read-only: `tmp/voynich-2026-12-16/ZL3b-n.txt` via `wave1/b1-corpus/data/tokens_zl.jsonl` (38,718 words, 8,089 types,
5,352 lines); `tokens_it.jsonl` for replication; `wave2/e1-bounds/data/latin_pg218.txt` (Latin prose) and
`timm_selfcitation.txt` (the E1 Timm/Schinner-style caricature) as controls.

Calibration targets measured on ZL before registration: token/type ratio **4.7865**, mean word length **4.4788**
glyphs.

Generated in this folder: 5 Schwartz corpora (seeds 20261220-20261224), 38,718 tokens each on the ZL line-length
sequence, plus a within-line shuffled control (SHUF) of the first corpus.

## Method

**Generator** (`src/schwartz.py`, spec fixed in the pre-registration). At each token, one of three moves:

1. **REUSE** (p_reuse): draw a uniformly random past token (equivalent to frequency-proportional draw from the
   growing lexicon - the scribe's own word stock, preferential attachment).
2. **COPY** (p_copy = 0.15): take a word from the last W = 10 tokens and edit it - per-glyph substitution with
   probability e from the positional letter habit, insertion and deletion each with probability e/4.
3. **FORGE** (p_forge = 1 - p_reuse - p_copy): a new word from ZL letter habit - length from the ZL length
   distribution, first glyph from the initial distribution, a first-order Markov chain over medial positions, final
   glyph from the end-glyph distribution conditioned on the previous glyph.

**Calibration**: grid search (p_reuse 0.20-0.60 step 0.025 after the registered 0.50-0.90 grid failed to reach the
target; e in {0.10, 0.20, 0.30, 0.40}; 3 seeds per point) minimising
`|log(TTR/4.7865)| + |meanlen - 4.4788|/4.4788`. Selected: **p_reuse = 0.375, p_copy = 0.15, e = 0.20**.

**Statistics**: the E1 code (`src/vstats.py`, copied unchanged from `wave2/e1-bounds/src/`) - Delta_dep =
I(last glyph of w_i; first glyph of w_{i+1}) minus its within-line permutation mean (999 permutations); Delta_edge =
I(first; last | length bucket) minus its within-bucket permutation mean (999 permutations); hapax rate = types with
count 1 / types.

## Results

### Calibration (5 final seeds)

| corpus | words | types | TTR | mean glyph length |
|---|---|---|---|---|
| ZL (target) | 38,718 | 8,089 | **4.7865** | **4.4788** |
| GEN seeds, mean | 38,718 | 7,925 | 4.8856 | 4.4799 |
| GEN range | - | 7,875-7,987 | 4.848-4.917 | 4.448-4.495 |

Mean TTR is 0.099 from target (registered tolerance 0.10 - **passes on the mean**); mean length is 0.001 from target
(tolerance 0.05 - passes). Per seed, 3 of 5 TTRs are within 0.10 and all lengths are within 0.05. The generator is
therefore calibrated on the two registered targets, at the edge of the TTR tolerance.

### Outcome statistics (999 permutations; Delta in bits)

| corpus | words | types | S_edge | S_dep | hapax rate |
|---|---|---|---|---|---|
| **ZL** | 38,718 | 8,089 | **0.2400** | **0.1800** | **0.6927** |
| IT (replication) | 37,759 | 8,026 | 0.2347 | 0.1657 | 0.6886 |
| LATIN (control) | 20,547 | 5,687 | 0.5802 | 0.0318 | 0.6075 |
| TIMM (control) | 38,000 | 13,128 | 0.2040 | 0.0055 | 0.5846 |
| SHUF (control) | 38,718 | 7,891 | 0.2480 | -0.0036 | 0.5404 |
| **GEN mean (5 seeds)** | 38,718 | 7,925 | **0.2452** | **-0.0030** | **0.5319** |
| GEN SD | - | - | 0.0118 | 0.0008 | 0.0075 |
| GEN range | - | - | 0.2243-0.2534 | -0.0034 to -0.0015 | 0.5224-0.5404 |

All permutation p-values are 0.001, except S_dep for GEN and SHUF where the observed MI is at or below the permutation
mean (p = 0.96-1.0). Magnitudes carry the information (as in E1).

### Pre-registered decision rules applied

| rule | threshold | observed | verdict |
|---|---|---|---|
| 1. S_dep reproduced | \|Delta - 0.1800\| <= 0.010 | mean -0.0030 (diff 0.183) | **NOT reproduced** (5/5 seeds < 0.05) |
| 2. S_edge reproduced | \|Delta - 0.2400\| <= 0.010 | mean 0.2452 (diff 0.0052) | mean passes, but **only 2/5 seeds** within 0.010 -> fails rule 4 |
| 3. Hapax reproduced | \|h - h_ZL\| <= 0.030 | mean 0.5319 (diff 0.1608) | **NOT reproduced** (0/5 seeds) |
| 5. Overall | rules 1 and 3 | - | **the Schwartz procedure does NOT reproduce the residual anomalies** |

**Answer: No.** At the Voynich token/type ratio and mean word length, the Schwartz procedure has essentially *zero*
within-line word dependency (-0.0030 bits, indistinguishable from the within-line shuffled control at -0.0036 and 60x
below ZL's 0.1800), and a much lighter vocabulary tail (hapax 0.532 vs 0.693). Edge-glyph coupling matches ZL on the
mean (0.245 vs 0.240) but with a seed spread 10x the permutation null SD, and E1 already showed edge coupling is
generic (Latin 0.580, Naibbe 0.279), so it is not evidence for this procedure specifically.

The failure is mechanistically expected: with a 10-token copy window and 15% copy share, only ~1.5% of adjacent pairs
are direct copies, so the last glyph of w_i has almost no channel to the first glyph of w_{i+1}. This is consistent
with Schwartz's own admitted failure of the word-to-word link and with VEILLE's summary of it.

Predictions registered: S_dep not reproduced - **confirmed**; S_edge reproduced/overshoot - mean confirmed but not
stable across seeds; hapax "no strong prior" - not reproduced.

## Limitations

- The Schwartz procedure is known here only second-hand (VEILLE's French summary); the preprint was not fetched. This
  is a plausible reconstruction, not the author's code, and its numbers cannot adjudicate the author's claims - only
  whether *this* implementation of the described procedure reproduces the anomalies.
- Only two summary targets (TTR, mean length) were calibrated; the copy window (W = 10), preferential-attachment
  reuse, edit model and Markov forge model were fixed by me. A different reconstruction - e.g. copying from the
  immediately preceding word - could raise S_dep; the calibrated TTR then constrains how much.
- The hapax rate is size-dependent. ZL and GEN are exactly size-matched (38,718 words), so that comparison is fair;
  Latin (20,547) and Timm (38,000) are context only.
- Five seeds; seed-to-seed spread of S_edge (SD 0.0118) is large relative to the permutation null SD (~0.001), which
  is why the registered 4/5-seed rule matters.
- S_dep is the E1 operationalisation (end-to-start glyph MI), not Tessio22's exact estimator; comparisons to ZL are
  within the same code and are valid, external numbers are not directly comparable.
- ZL is the only transcription used for calibration; IT replicates the reference values (0.2347 / 0.1657 / 0.6886).

## Next test

1. Add a third calibration target (the frequency spectrum, e.g. the share of types at count 1-3) and refit; if the
   hapax gap cannot be closed while keeping TTR, the vocabulary tail is a genuine failure of the procedure.
2. Parameterise the copy source explicitly (window W, recency weight) and solve for the adjacent-copy share needed to
   reach ZL's 0.18 bits of S_dep; compare with the TTR cost. Prediction: reaching 0.18 requires most adjacent pairs to
   be near-exact copies, which would collapse the type count.
3. Add the E1 positional model (line-position classes) to see whether any line-grammar component can raise S_dep
   without a copying channel.
4. Compare the frequency spectrum and vocabulary growth curve of GEN vs ZL vs Timm to locate where the tails differ.

## Reproduction

```bash
cd wave3/c5-schwartz
python3 src/calibrate.py     # data/calibration.json  (grid search, ~1 min)
python3 src/run_gen.py       # data/corpora/gen_seed*.txt, data/generated_summary.json
python3 src/measure.py       # data/results.json       (999 permutations per statistic, ~1 min)
```

Files: `PRE-REGISTRATION.md`, `REPORT.md`; `src/schwartz.py` (generator), `src/vstats.py` (statistics, copied from
E1), `src/calibrate.py`, `src/run_gen.py`, `src/measure.py`, `src/basic_counts.py`; `data/calibration.json`,
`data/generated_summary.json`, `data/results.json`, `data/corpora/`.
