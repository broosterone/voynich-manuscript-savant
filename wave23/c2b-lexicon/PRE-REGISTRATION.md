# Pre-registration - C2b lexicon crib

Workstream C2b, wave 23, Voynich assault. Written 2026-12-17 **before any solver
run in this workstream**. Development uses only the dev split; the held-out
eval split is decoded once with the final configuration, which is hashed in
`RUN_CONFIG.txt` before that decode.

## Question

Can a crib/lexicon-constrained solver recover the Latin plaintext of the
Naibbe control given (a) the ciphertext, (b) a character LM trained on a
*different* Latin text, and (c) a crib lexicon of the K most frequent word
forms of that LM corpus? If and only if the pre-registered criteria are met
on the held-out split is the method applied to ZL3b-n.txt.

## Data (reused unchanged, read-only)

- Calibration plaintext/ciphertext: C2 split of Gellius (Gutenberg #25861)
  Naibbe-encrypted (`naibbe.py`, 78-card deck, respacing 17).
  dev: 287 lines, 10,266 tokens, 15,654 letters;
  eval: 194 lines, 7,017 tokens, 10,650 letters.
- LM: Cicero In Catilinam (Gutenberg #39355), 12,280 words.
- sha256: dev_cipher d0b4fdca..., eval_cipher 7934ad32..., eval_truth
  3b3d6cdf..., eval_truth_tokens 1a7ec44f..., latin_lm d03309ee...
  (full hashes in `data/HASHES.txt`).
- The truth files are read only by the evaluator, never by the solver.

## Allowed resources - how many anchored words

The crib lexicon is the K most frequent lower-case word forms of the LM
corpus, computed mechanically (no hand-picking):

- **K = 20 (primary condition)**
- K = 50 (secondary condition)
- full lexicon, all 4,277 types (diagnostic upper bound, NOT a crib
  scenario and can never validate the method)

The solver is never told *where* the crib words occur and never sees any
plaintext letters. The crib lexicon is the only extra resource relative to
C2.

## Method family

Lexicon-constrained word-segmentation EM over a token-level key:

- The token structure of the Naibbe family is known: every ciphertext token
  is 1 or 2 plaintext letters. The key is q(t -> s) for every token type t
  and every 1-2 letter string s.
- Generative story: the plaintext is a sequence of words; each word is a
  crib-lexicon word (probability 1-lambda) or an unknown word scored by the
  character LM (lambda). The observed token boundaries chunk each word's
  letters into 1-2 letter pieces, each emitted by q.
- E-step: forward-backward over (token position x LM state); M-step:
  expected counts renormalise q. Decoding: Viterbi.
- Restarts from different initialisations, ranked by the LM score of the
  decoded text (same selection rule as C2).
- Budget cap: at most 8 restarts x 12 EM rounds per condition. The exact
  final configuration (restarts, rounds, lambda, LM order, initialisation)
  is chosen on dev only and written to `RUN_CONFIG.txt` before the eval
  decode.

## Metrics (held-out eval lines, same evaluator as C2)

- **Token accuracy (primary)**: fraction of tokens whose decoded 1-2 letter
  plaintext exactly equals the truth.
- **Character accuracy (secondary)**: matched letters / truth letters under
  a per-line optimal Levenshtein alignment, summed.
- Reported for the single best restart by LM score, plus the best restart
  by dev accuracy for diagnosis.

## Success criteria

- **Validated iff token accuracy >= 0.60 AND character accuracy >= 0.80**
  on the held-out eval split, in the primary K = 20 condition.
- Both criteria are required. A token-only pass is reported as
  "token-validated only" and does **not** authorise a Voynich run.
- If K = 20 fails and K = 50 passes, the verdict is "passes with 50
  cribs", not the primary pass; no Voynich run.
- Descriptive "partial signal" flag: character accuracy >= 0.33.
- Note: unlike the atom-majority control of Q64 (ceiling 0.783), the
  token-level key can in principle represent the truth exactly, so
  character accuracy 0.80 is attainable in this model class.

## Controls (same held-out lines)

1. Random mapping (same token inventory, random letters).
2. Marginal-frequency mapping (no LM, no cribs).
3. Identity control on plain Latin: the same pipeline on unencrypted
   Gellius with the same 1-2 letter chunking; it must recover the identity
   key for the machinery to be trusted at all.
4. Crib-coverage statistic: with the true key, the fraction of tokens that
   fall inside occurrences of crib words (upper bound on direct anchoring).
5. Oracle-location diagnostic: the solver is given the true locations of
   crib-word occurrences (uses truth; control only) - measures how well
   propagation can do at best.

## Kill criteria and honesty

- A negative result is a deliverable, not a failure.
- No Voynich run unless both primary criteria pass.
- Thresholds and criteria in this file are not changed after the fact;
  dev experiments and dead ends are reported.
- If the identity control (3) fails, no conclusion about Naibbe is drawn.
