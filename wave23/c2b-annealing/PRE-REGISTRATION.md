# Pre-registration - C2b annealing calibration on Naibbe

Written **before** the held-out evaluation split was solved. The development
split (`data/dev_*`) was used to develop and tune the solver; the evaluation
split (`data/eval_*`) had not been decoded with the final configuration at the
time of writing.

## Question

Can an unsupervised solver recover the Latin plaintext of a Naibbe-encrypted
text - with no access to the glyph tables or the plaintext - using only the
ciphertext and a character n-gram LM trained on a different Latin text,
when the atom-to-letter key is searched by **simulated annealing initialised
from a latent-class factorisation of token bigram counts** (the path proposed
in `wave2/c2-solver/REPORT.md`)?

## Data

Identical to the C2 calibration, so the numbers are directly comparable:

- LM training text: Cicero, *In Catilinam* (Gutenberg #39355),
  `data/latin_lm.txt`, 1,256 lines / 12,280 words.
- Calibration plaintext: Aulus Gellius stories (Gutenberg #25861),
  `data/latin_plain.txt` - a *different* text from the LM corpus.
- Ciphertext: the C2 Naibbe encodings (`naibbe.py`, 78-card deck, respacing
  17, unambiguous mode), dev/eval split 60/40 by `wave2/c2-solver/src/make_calibration.py`.
- Held-out evaluation split: 194 lines, 7,017 tokens, 10,650 plaintext letters.
- The solver never sees `data/eval_truth*`.

## Method (fixed before the eval run)

`src/run.py solve` with:

- **Atoms**: BPE over ciphertext tokens, `--merges 450` (selected on dev).
- **Initialisation**: shared-K latent-class factorisation of the token
  bigram count matrices against the Latin letter-bigram matrix,
  `--init shared --inits 4` (500 EM iterations).
- **Search**: heat-bath Gibbs annealing over the hard atom-to-letter key on
  the generative objective (multinomial emission likelihood normalised per
  letter + order-3 Witten-Bell LM of the decoded letter stream),
  `--objective gen`, geometric temperature 2.0 -> 0.02 over 120 sweeps,
  12 final greedy sweeps, 2 homophone-group swap proposals per sweep,
  **no per-atom delta scaling**, `--restarts 8 --seed 20261217`.
- **Selection**: the restart with the best generative objective is kept.

Exact command for the eval run:

```
python3 src/run.py solve --cipher data/eval_cipher.txt --lm data/latin_lm.txt \
  --truth data/eval_truth.txt --truth-tokens data/eval_truth_tokens.json \
  --outdir results/eval_final --merges 450 --restarts 8 --sweeps 120 \
  --greedy 12 --inits 4 --seed 20261217 --objective gen --init shared
```

## Metrics (held-out lines)

- **Token accuracy (primary)**: fraction of ciphertext tokens whose decoded
  plaintext exactly equals the true 1-2 letter token plaintext.
- **Character accuracy (secondary)**: matched letters / true letters under an
  optimal Levenshtein alignment, per line, summed.

## Success criteria

- **Validated** only if token accuracy >= 0.60 **and** character accuracy >= 0.80.
- Descriptive "partial signal" flag if character accuracy >= 0.33.
- If the criteria are not met, the solver is **not** applied to ZL3b-n.txt;
  the best achieved numbers are reported instead.

## Controls

- Oracle atom-to-letter key from the truth (dev only): upper bound of the
  decode model.
- Monoalphabetic known-answer control (`src/make_mono.py`, dev): the same
  pipeline on a non-homophonic substitution of the same plaintext - it must
  solve this easily, otherwise a negative Naibbe result is uninformative.
- Random and marginal-frequency keys (dev/eval).

## Fixed budget

The command above is the whole budget: 8 restarts x (120 annealed + 12 greedy
sweeps) x 465 atoms, one re-run of each restart. No parameter is changed after
this file is written.
