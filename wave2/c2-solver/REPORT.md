# C2 solver - calibration on Naibbe

## Question

Can an unsupervised solver recover the Latin plaintext of a Naibbe-encrypted
text - with no access to the glyph tables - using only the ciphertext and a
character n-gram LM trained on a different Latin text? This is the calibration
gate for applying a Voynich-style solver to the Voynich manuscript (ZL3b-n).

## Data

- **LM training**: Cicero, *Speeches against Catilina* (Project Gutenberg
  #39355), Latin body only: 1,256 lines / 12,280 words
  (`data/latin_lm.txt`). Fetched from gutenberg.org.
- **Calibration plaintext**: Aulus Gellius stories (Project Gutenberg #25861),
  Latin body only: 491 lines / 4,623 words (`data/latin_plain.txt`). A
  *different* text from the LM corpus, so the plaintext cannot be memorised.
- **Ciphertext**: Naibbe encoding of the Gellius text with the wave-1
  encoder (`wave1/c1-naibbe/src/naibbe.py`, published tables, 78-card deck,
  respacing 17, no space-deletion variant). Dev split (60%): 287 lines,
  10,266 tokens, 15,654 plaintext letters. Held-out eval split (40%, untouched
  during development): 194 lines, 7,017 tokens, 10,650 letters.

## Method

`src/solver.py`, fully unsupervised (the truth files are only read by the
evaluator):

1. **Atom discovery**: byte-pair encoding on the ciphertext, per token
   (300 merges), so atoms never cross token boundaries. BPE atoms are the
   candidate glyph inventory.
2. **Letter mapping**: hard EM. Each atom carries a distribution q over 26
   letters; every round Viterbi-decodes each line with an interpolated
   character trigram LM over the concatenated letters, then re-estimates q.
3. **Re-segmentation**: with q fixed, each token is re-segmented by beam DP
   (width 16) maximising atom prior + trigram score; EM is then repeated.
4. Multiple restarts; the restart with the best full 5-gram LM score is kept.

The LM (Witten-Bell interpolation, order 5) reaches -2.29 (order 3), -2.38
(order 5) and -2.61 (order 7) nats/letter on the held-out Gellius plaintext.

**Fixed search budget** (pre-registered, unchanged for every run):
`--merges 300 --restarts 3 --rounds 5 --seed 20261216`, alpha = 0.2, one
re-segmentation per restart.

## Pre-registration

`PRE-REGISTRATION.md` (sha256
`50dc249a6282de1caa63a49fec7516e2d7e72ab2c9b9edd77ba3105a2406ee19`) was
written before the held-out split was decoded. Success criteria: token
accuracy >= 0.60 **and** character accuracy >= 0.80. The dev split was used
for development only.

## Results

Held-out eval split (194 lines), identical configuration:

| run | char accuracy | token accuracy | LM score |
|---|---|---|---|
| **solver (3 restarts)** | **0.228** | **0.035** | -30,580 |
| control: random mapping | 0.123 | 0.014 | - |
| control: marginal-frequency mapping (no LM) | 0.126 | 0.021 | - |

Dev split, for reference: char accuracy 0.245, token accuracy 0.063.

**Verdict against the pre-registered criteria: NOT VALIDATED.**
Token accuracy 0.035 < 0.60 and character accuracy 0.228 < 0.80. The
descriptive "partial signal" flag (char accuracy >= 0.33) is not met either.
Per the pre-registration, the solver is **not** applied to ZL3b-n.txt; a
negative calibration is reported instead.

## Controls and diagnostics (where it fails)

- **Segmentation is not the main bottleneck.** On dev, BPE atom boundaries
  vs. true Naibbe glyph boundaries: precision 0.706, recall 0.727, F1 0.716.
- **The homophonic mapping is.** Feeding the solver the *true* glyph
  segmentation (327 atoms) and running the same EM mapping (4 restarts x 12
  rounds) reaches only 0.052 token accuracy (best LM score -45,592). Even a
  perfect segmentation leaves the many-to-one letter assignment essentially
  unsolved by LM-scored EM.
- Frequency matching explains a large share of the result: on the true
  segmentation a pure frequency partition (no LM) reaches 0.033 token
  accuracy, and on the BPE segmentation the marginal-frequency control
  reaches 0.021 (solver: 0.035). The LM roughly doubles the frequency
  baseline but cannot break the homophony.

## Limitations

- Homophonic substitution with ~18 glyphs per letter is a very hard
  unsupervised search; the LM alone cannot tell which atoms are homophones of
  the same letter, and hard EM converges to a Latin-like but wrong local
  optimum.
- The Latin LM is small (60k letters); higher-order LMs overfit.
- Naibbe drops word boundaries, so the plaintext has no spaces to help the LM.
- Token accuracy is a harsh exact-match metric; character accuracy is more
  forgiving but also far from the bar.

## Next test

Before any Voynich application: a mapping attack that uses the plaintext
bigram structure jointly over the prefix/suffix atom matrices (a latent-class
factorisation of the token bigram counts, mapped onto Latin bigram
statistics), plus simulated annealing over the atom-to-letter key instead of
hard EM. Re-run this same calibration (new pre-registration, same held-out
split) and only proceed to ZL3b-n.txt if the criteria are met.

## Reproduce

```
python3 src/prepare_data.py         # Latin corpora from the two Gutenberg files
python3 src/make_calibration.py     # Naibbe-encode Gellius, dev/eval split
python3 src/solver.py --cipher data/eval_cipher.txt --lm-text data/latin_lm.txt \
  --outdir data/results_eval --truth data/eval_truth.txt \
  --truth-tokens data/eval_truth_tokens.json \
  --merges 300 --restarts 3 --rounds 5 --seed 20261216
python3 src/controls.py            # random / marginal controls + segmentation F1
```
