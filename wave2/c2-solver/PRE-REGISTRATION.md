# Pre-registration - C2 solver calibration on Naibbe

Written before the held-out evaluation run. The development split
(`data/dev_*`) was used to build and debug the solver; the evaluation split
(`data/eval_*`) has not been decoded at the time of writing.

## Question

Can the unsupervised solver (`src/solver.py`) recover the Latin plaintext of
a Naibbe-encrypted text without access to the glyph tables or the plaintext,
using only the ciphertext and a character 5-gram LM trained on a different
Latin text (Cicero, Gutenberg #39355)?

## Data

- Calibration plaintext: Aulus Gellius stories (Gutenberg #25861), Latin body
  only, split 60/40 into dev/eval lines by `src/make_calibration.py`.
- Ciphertext: Naibbe encoding (`naibbe.py`, 78-card deck, respacing 17,
  no space-deletion variant), seed 20261216 (dev) / 20261217 (eval).
- Held-out evaluation: 194 lines, 7,017 tokens, 10,650 plaintext letters.
- The solver never sees `data/eval_truth*`.

## Metrics (held-out lines)

- **Token accuracy (primary)**: fraction of ciphertext tokens whose decoded
  1-2 letter plaintext exactly equals the true token plaintext.
- **Character accuracy (secondary)**: matched letters / true letters under an
  optimal Levenshtein alignment, per line, summed.

## Success criteria

- **Validated** only if token accuracy >= 0.60 AND character accuracy >= 0.80.
- Descriptive "partial signal" flag if character accuracy >= 0.33 (roughly
  3x the random-mapping baseline).
- Failure of the primary criterion means the solver is **not** applied to
  ZL3b-n.txt; a negative calibration is reported instead.

## Controls

Run on the same held-out lines where possible:
1. Random mapping (atoms to random letters, same segmentation).
2. Marginal-frequency mapping (atoms to letters by frequency rank only, no LM).
3. Oracle diagnostics on dev (development-only, uses truth): true glyph
   segmentation + EM mapping; BPE segmentation + oracle letter mapping.

## Fixed search budget

Every solver invocation uses exactly:

```
--merges 300 --restarts 3 --rounds 5 --seed 20261216
```

with `alpha=0.2`, `reseg_rounds=1` (one beam re-segmentation per restart,
beam width 16). That is 3 restarts x (5+5 EM rounds + 1 re-segmentation) = 30
EM rounds and 3 re-segmentations. No parameter is changed after this file is
written; the same configuration and budget is used for the ZL3b run if the
criteria are met.

## Environment

- LM: Witten-Bell interpolated character 5-gram trained on `data/latin_lm.txt`
  (Cicero Catilinarians, 12,280 words).
- Solver: `src/solver.py`, Python 3.14, numpy 2.4.
