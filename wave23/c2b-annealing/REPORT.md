# C2b - Annealing solver, recalibration on Naibbe

**Verdict: NOT VALIDATED.** Pre-registered criteria (held-out token accuracy
>= 0.60 and character accuracy >= 0.80) are not met: **token 0.147, character
0.269**. Per the pre-registration the solver is not applied to the Voynich
manuscript; this report documents the best achieved and why it falls short.

## Résumé (français)

Le solveur C2 est recalibré avec un recuit simulé sur la clé atome->lettre,
initialisé par une factorisation à classes latentes des bigrammes de jetons.
Deux corrections déterminantes sont apportées : (i) le « tenseur de trigrammes »
de C2 était en fait un modèle unaire (le LM d'ordre 5 ne contient que des
contextes de longueur 4), et (ii) l'objectif purement LM s'effondre sur des
textes répétitifs du type « estest ». L'objectif retenu est donc une
vraisemblance générative : émission multinomiale normalisée par lettre plus LM
trigramme du texte décodé. Sur la segmentation en glyphes véritable, cette
approche atteint 0,82 (jetons) / 0,88 (caractères) ; mais avec les atomes BPE,
la meilleure calibration honnête reste à 0,185 / 0,306 sur le dev et
0,147 / 0,269 sur l'évaluation tenue à l'écart. Les seuils pré-enregistrés ne
sont pas atteints ; aucune exécution n'est faite sur le manuscrit.

## 1. Question

Can an unsupervised solver recover the Latin plaintext of a Naibbe-encrypted
text - with no access to the glyph tables - using only the ciphertext and a
character LM trained on a different Latin text, when the atom-to-letter key
is searched by simulated annealing initialised from a latent-class
factorisation of token bigram counts? This is the path proposed in
`wave2/c2-solver/REPORT.md` ("Next test").

## 2. Data

Identical to C2 so the numbers are directly comparable (copied from
`wave2/c2-solver/data`, unchanged):

- LM text: Cicero, *In Catilinam* (Gutenberg #39355), 1,256 lines.
- Calibration plaintext: Aulus Gellius stories (Gutenberg #25861) - a
  different text from the LM corpus.
- Naibbe ciphertext (78-card deck, respacing 17, unambiguous mode), dev/eval
  split 60/40: dev 287 lines / 10,266 tokens / 15,654 letters, eval 194 lines
  / 7,017 tokens / 10,650 letters.

## 3. Method

`src/` (all code written for this workstream):

- `cipher.py`: corpus handling and BPE atom discovery (BPE copied from C2).
- `lm.py`: the C2 Witten-Bell character LM (verified to give the identical
  score as C2's on the same text).
- `latent.py`: latent-class initialisation.
- `anneal.py`: heat-bath Gibbs annealing over the hard atom-to-letter key
  with exact incremental deltas.
- `metrics.py`, `diagnose_key.py`, `make_mono.py`, `run.py`.

### 3.1 A bug found in the C2 solver

C2's `solver.py` builds its search LM from `CharLM(order=5)` via
`trigram_tensor()`, i.e. `T[x,y,l] = log P(l | (x,y))`. But an order-5 LM
stores only 4-symbol contexts, so the 2-symbol context is never found and
`prob()` always backs off to the unigram. Numerically verified:
`T[x,y,:]` is identical for every (x,y). C2's Viterbi mapping and
re-segmentation therefore ran on a **unigram** LM plus the atom prior, which
largely explains why its mapping barely beat the frequency baseline. This
workstream uses a genuine order-3 LM for search.

### 3.2 Objective

The pure LM objective is gameable: annealing on it converges to repetitive
text over a handful of letters ("astetsiisaetet...", 9 letters used) with an
order-3 LM score of -2.41 nats/letter, close to real Latin (-2.28) - the LM
cannot tell the collapse from Latin - while token accuracy stayed at 0.078. The fix is a proper generative objective:

    score(key) = sum_a n_a log(n_a / n_{key[a]}) + log P_LM(decoded text)

The first term is the multinomial emission likelihood of the atoms of each
letter (normalised per letter, so piling every atom onto one letter is
penalised); the second is the trigram LM of the decoded letter stream. Both
terms are computed with exact incremental deltas (verified to 1e-11 against
full recomputation, including the overlapping-trigram case when an atom
occurs in adjacent positions).

### 3.3 Latent-class initialisation

Every token boundary joins the last letter of one token to the first letter
of the next, and the first and last letters of a multi-atom token are also
adjacent Latin letters. Counting these atom pairs gives matrices
`M ~ K N K^T` where `N` is the Latin letter-bigram matrix and `K` the
atom->letter distribution (shared between the left and right role).
`K` is fitted by EM (500 iterations, 4 random restarts, best likelihood
kept). A variant with separate left/right matrices `A N B^T` was also
implemented; both give the same initialisation quality (token 0.044).

### 3.4 Search

Heat-bath Gibbs over the key: for every atom, the exact delta of all 26
candidate letters is computed and a letter is sampled from the Boltzmann
distribution; the temperature is geometric from 2.0 to 0.02 over 120 sweeps,
followed by 12 greedy sweeps. Two homophone-group swap proposals per sweep
(Metropolis on the full score). 8 restarts, ranked by the generative
objective. A per-atom delta normalisation was tried first and is *harmful*
(it flattens the signal of frequent atoms: best token accuracy on true
segmentation 0.15 with it, 0.82 without); the final solver does not use it.

## 4. Pre-registration

`PRE-REGISTRATION.md`, sha256
`29827558d72bfa3e18e86330077b6191df963824dec9d9f784ba0d061e53cf2f`,
written before the eval split was solved. Exact command:

    python3 src/run.py solve --cipher data/eval_cipher.txt --lm data/latin_lm.txt \
      --truth data/eval_truth.txt --truth-tokens data/eval_truth_tokens.json \
      --outdir results/eval_final --merges 450 --restarts 8 --sweeps 120 \
      --greedy 12 --inits 4 --seed 20261217 --objective gen --init shared

The merge count (450) was selected on dev only (see 7.3). No parameter was
changed after the pre-registration was written.

## 5. Results

Held-out eval split (194 lines, 7,017 tokens), BPE 450 merges:

| run | token accuracy | char accuracy |
|---|---|---|
| **C2b annealing (pre-registered)** | **0.147** | **0.269** |
| C2 hard EM (previous wave, same split) | 0.035 | 0.228 |
| control: random key | 0.024 | 0.117 |
| control: marginal-frequency key | 0.080 | 0.234 |
| ceiling: oracle key (dev, uses truth) | 0.674 | 0.761 |

Dev split, same configuration: token 0.185, char 0.306.

The primary bar (0.60) is missed by a factor of 4.1; the descriptive
"partial signal" flag (char >= 0.33) is not met either. Note that even the
oracle key at this segmentation stays below the 0.80 character bar: with
BPE atoms the pre-registered bar is not reachable even with the true
mapping, only with the true segmentation (7.1).

## 6. Controls (dev, known answers)

| control | token | char |
|---|---|---|
| monoalphabetic known-answer control, merges 0 | **0.999** | **0.9996** |
| monoalphabetic known-answer control, merges 450 | 0.251 | 0.304 |
| Naibbe, true glyph segmentation + annealing (diagnostic) | **0.822** | **0.880** |
| Naibbe, true glyph segmentation, true key (diagnostic) | 0.846 | 0.896 |

The monoalphabetic control encrypts the same plaintext with the same
respacing but a 1-1 substitution (`src/make_mono.py`). At its natural
granularity the solver recovers it essentially perfectly, so the machinery
(init + annealing + objective) is sound; the failure on Naibbe is specific to
the homophonic problem and to the atom granularity.

## 7. Diagnostics - where it fails

### 7.1 Mapping vs segmentation

With the true glyph split (327 atoms, recovered from the tables + truth,
development-only), the same annealer reaches token 0.822 / char 0.880, and
its generative score (-79,665) is close to the true key's (-80,008, token
0.846). So the mapping *is* solvable when atoms are exact. With BPE atoms the
same method gets 0.15-0.23. The bottleneck is the atom segmentation, not the
annealer.

### 7.2 The atom granularity is a fundamental tension

The optimal BPE merge count depends on the cipher: a monoalphabetic cipher
wants single characters (merges 0), Naibbe wants atoms close to its 5-letter
average glyphs. Single-run dev sweep at 4 restarts:

| merges | atoms | tokens >2 atoms | glyph boundary F1 | token | char |
|---|---|---|---|---|---|
| 150 | 167 | 0.172 | 0.622 | 0.072 | 0.296 |
| 300 | 315 | 0.032 | 0.716 | 0.007 | 0.242 |
| 450 | 465 | 0.016 | 0.678 | 0.231 | 0.342 |
| 600 | 615 | 0.011 | 0.626 | 0.051 | 0.237 |

The spread between merge counts (0.007-0.231) is of the same order as the
run-to-run spread at a fixed merge count, so this table mostly documents
variance: no granularity is reliably good. 450 was selected as the best dev
value, which is exactly the kind of selection the pre-registration has to be
honest about.

### 7.3 Error structure (dev, 450 merges, 8 restarts)

Token accuracy is 0.319 on true 1-letter tokens but only 0.064 on true
2-letter tokens (both letters must be exact). Decoded token lengths are
{1: 5835, 2: 4270, 3: 158, 4: 3} against true {1: 4878, 2: 5388}: about 960
true 2-letter tokens decode as 1 letter (atoms merged across the glyph
boundary). The key uses 21 of 26 letters.

## 8. Limitations

- The Latin LM is small (60k letters) and the search LM is order 3; the
  order-5 score is only used for ranking.
- The emission model treats atoms of one glyph as independent; a token-level
  model with the exact 1-2 letters constraint would be more faithful.
- The Gibbs sampler explores one atom at a time; the landscape has many
  near-optimal keys (the true key's score is reached by wrong keys).
- The controls that use truth (oracle key, true segmentation) are
  development diagnostics, not solver results.

## 9. Reproduce

    python3 src/make_mono.py
    python3 src/run.py solve --cipher data/dev_cipher.txt --lm data/latin_lm.txt \
      --truth data/dev_truth.txt --truth-tokens data/dev_truth_tokens.json \
      --outdir results/dev_m450 --merges 450 --restarts 8 --sweeps 120 \
      --greedy 12 --inits 4 --seed 20261217 --objective gen --init shared
    python3 src/run.py solve --cipher data/eval_cipher.txt --lm data/latin_lm.txt \
      --truth data/eval_truth.txt --truth-tokens data/eval_truth_tokens.json \
      --outdir results/eval_final --merges 450 --restarts 8 --sweeps 120 \
      --greedy 12 --inits 4 --seed 20261217 --objective gen --init shared

Results are in `results/` (dev_m450, eval_final, eval_random, eval_freq,
dev_oracle450, mono_dev, mono_dev_m0).
