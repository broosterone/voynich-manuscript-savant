# Pre-registration - C3 unvalidated solver run on ZL3b-n

Written **before** the solver was run on the manuscript or on the null.
This run exists only because the project lead explicitly asked to apply the
C2 solver to the manuscript after it failed calibration. Nothing here can
validate a reading: the calibration gate was **NOT VALIDATED** (held-out
token accuracy 0.035 < 0.60, character accuracy 0.228 < 0.80 on the Naibbe
control). All metrics below are **descriptive only** and are reported
regardless of outcome.

## Exact solver configuration (inherited, unchanged)

- Solver: `src/solver.py`, byte-identical copy of
  `wave2/c2-solver/src/solver.py` (sha256
  `fa1d28644ac4310c13c0cd6370219e2e4061e67eb8a510e5d66a5169ef843dae`).
- LM: Witten-Bell interpolated character 5-gram trained on the same
  `latin_lm.txt` (Cicero, Gutenberg #39355; sha256
  `d03309eef92ae5f0a3e5cf6e5dda2490ff1cc8cf9f59ed9a56996a1cd2131335`).
- Budget: `--merges 300 --restarts 3 --rounds 5 --seed 20261216`,
  alpha = 0.2, beam width 16, `reseg_rounds = 2`.
- The calibration metrics were reproduced **exactly** with these settings
  (lm_score -30580.2633959375, restart scores
  [-30580.2633959375, -31078.347280094564, -34258.130088629194],
  token accuracy 0.03548525010688328), so this is the configuration that
  actually produced the C2 calibration result. Note the discrepancy: the C2
  PRE-REGISTRATION text describes `reseg_rounds = 1` ("one re-segmentation
  per restart"), but the CLI default - and the run that produced the
  published metrics - is 2. The identical, reproduced configuration is
  used here.

## Input

- ZL3b-n.txt (Beinecke MS 408, EVA), parsed with the project IVTFF parser:
  paragraph-type lines only, clean `[a-z]+` tokens, >= 2 tokens per line.
  4,103 lines, 34,754 tokens, 173,333 EVA characters
  (`data/ZL3b_tokens.txt`, sha256
  `ca75f082fe3391de4ebf415aec693b1575e4085b2afac0fdc70bbfbf648f5086`).

## Runs (each with exactly the budget above)

1. **Manuscript**: ZL3b tokens.
2. **Shuffled-Voynich null**: every token's characters randomly permuted
   (within token), preserving line lengths, token lengths and the exact
   corpus character multiset; seed 20261216
   (`data/ZL3b_shuffled_tokens.txt`, sha256
   `ac069428abbd0c608bb1221bc5eb1078a108a6c52441b2b6c6867ac67156ad8c`).

Both runs are executed by `src/run_capture.py`, which contains the search
loop of `Solver.run()` verbatim (same RNG calls and order) and only adds
serialization of per-restart state. It was verified to reproduce the CLI
metrics exactly on the calibration eval split before use.

## Pre-registered descriptive metrics

For the decoded text of each run (best restart):

- **M1 letter-frequency chi-square**: decoded letter counts vs the Latin
  unigram distribution of the LM corpus, df = 25, with p-value (scipy).
- **M2 attested-token fraction**: fraction of decoded tokens that occur as
  a substring of the LM corpus letter stream (`latin_lm.txt`, letters only,
  concatenated).
- **M3 mean LM log-probability per letter**: full-order 5-gram score of the
  decoded text (the same score the solver ranks restarts by) divided by the
  number of letters.
- **M4 token length**: mean and distribution of decoded token lengths.
- **M5 bigram coverage**: fraction of adjacent letter bigrams in the decoded
  letter stream that occur at least once in the LM corpus.

Reference values for M1-M5 are computed identically on the Gellius Latin
plaintext (`wave2/c2-solver/data/latin_plain.txt`, out-of-sample for the LM)
and on the shuffled-null decoding.

- **Stability**: for every atom, the top letter (`argmax q`) in each of the
  3 restarts. Report (a) fraction of atoms with the same top letter in all
  3 restarts, (b) mean pairwise agreement over the 3 pairs.

## Interpretation rule

Because the solver failed its Naibbe calibration, no outcome below -
including a high LM score, a Latin-like letter distribution, or perfect
restart stability - can validate a reading or a mapping. Conversely, a poor
outcome is not evidence against any other Voynich hypothesis; it is a
property of this solver on this input. Results are reported in full,
without post-hoc thresholds.
