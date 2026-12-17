# C2b - Bigram-HMM/transducer attack on Naibbe: recalibration

Workstream C2b, wave 23, Voynich assault, 2026-12-17.
Folder: `wave23/c2b-hmm/`. Pre-registration: `PRE-REGISTRATION.md`
(sha256 `c2013867...8451cc`), written before the held-out evaluation run.
No word of the Voynich manuscript is assigned a meaning anywhere here.

## Résumé (français)

Question : une attaque par modèle de bigrammes du texte clair (chaîne de Markov
cachée sur les lettres, segmentation des jetons et homophonie marginalisées
exactement, recherche par recuit sur la clé) peut-elle retrouver le latin en clair
d'un texte chiffré avec Naibbe, sans les tables de glyphes, avec un modèle de langue
latin entraîné sur un AUTRE texte ? Sur le contrôle de calibration de C2 (Gellius
chiffré, découpage dev/éval identique, LM Cicéron), la réponse pré-enregistrée est
non : 0,081 (jetons) et 0,373 (caractères) contre 0,60 / 0,80 exigés. Le diagnostic
est net : avec la segmentation vraie (contrôle oracle, tables et vérité utilisées
pour la segmentation seule), la même attaque atteint 0,857 / 0,903 sur dev, et le
contrôle à réponse connue atteint 0,904 / 0,936 avec segmentation oracle mais
0,234 / 0,433 avec la segmentation apprise. Le goulot d'étranglement est donc la
segmentation non supervisée et la fragilité de la correspondance conjointe à ses
erreurs, pas le modèle de bigrammes lui-même. Le solveur n'est pas appliqué au
manuscrit.

## 1. Question and prior state

C2 (`wave2/c2-solver`) failed its Naibbe calibration: token 0.035, char 0.228
against 0.60 / 0.80, with BPE atoms + hard EM + a character 5-gram LM. Its
diagnosis: segmentation is not the main bottleneck (BPE boundary F1 0.716);
the homophonic mapping is (true segmentation + the same EM: 0.052 token).
Q64 (`wave21/q64`) confirmed that bigger budgets and even an oracle LM do
not close the gap (best 0.062 token); an oracle mapping control (P1) reaches
0.711 / 0.783, so the metric itself can reach the bar.

This workstream asks the C2 question with a model that matches the cipher's
actual structure: tokens are 1 or 2 glyphs (unigram, or prefix+suffix), each
glyph is a homophone of one letter, and the plaintext is a character bigram
chain.

## 2. Data

Read-only inputs, identical to C2 for comparability:

| role | file | content |
|---|---|---|
| LM training | `data/latin_lm.txt` | Cicero, In Catilinam (Gutenberg #39355), 69,553 normalised letters |
| control plaintext | `data/latin_plain.txt` | Aulus Gellius (Gutenberg #25861) |
| ciphertext dev | `data/dev_cipher.txt` | Naibbe of Gellius dev split (287 lines, 10,266 tokens, 15,654 letters) |
| ciphertext eval | `data/eval_cipher.txt` | Naibbe of Gellius eval split (194 lines, 7,017 tokens, 10,650 letters) |

Normalisation is the Naibbe one (a-z minus j,k,w, 23 letters). The tables
(`data/naibbe_tables.csv`) are used only for diagnostics and controls
(oracle segmentation, oracle key ceiling), never by the solver.

## 3. Method

- **Segmentation** (`src/lexicon.py`): unigram-LM EM over token segmentations;
  a token is 1 glyph (unigram state U) or 2 glyphs (prefix P + suffix S);
  separate piece distributions per state; hard cap of 150 pieces per state
  (MDL-style constraint: without it the EM collapses to "every token is a
  glyph"); 25 rounds. Validity of the Viterbi segmentation against the true
  Naibbe glyph split on dev: **0.864** (fraction of tokens whose pieces are
  valid for the true letters, with the right piece count).
- **Mapping** (`src/hmm.py`, `src/keyclimb.py`): the plaintext letter chain
  with Latin bigram transitions P(b|a) (add-0.5 over 23 letters); a key maps
  every (state, glyph) to one letter; segmentation alternatives are
  marginalised exactly in forward-backward (HMM EM), and the final attack is
  an annealed swap search over the key scored by the character trigram
  log-likelihood (Cicero LM, Witten-Bell, 2.33 nats/letter cross-entropy on
  the Gellius plaintext); 3 restarts x 100 sweeps, T = 1.0 -> 0.02, seed
  20261216; best penalised score kept (unsupervised selection).
- **Iterated re-segmentation** (`src/iterate.py`, post-hoc): after an attack,
  each token is re-segmented with the current key (the alternative whose
  letters maximise the plaintext LM score in context), and the attack is
  re-run from the previous key.

## 4. Results

Held-out eval split (194 lines, 7,017 tokens, 10,650 letters), pre-registered
configuration:

| run | token acc | char acc |
|---|---|---|
| annealed key search, restart 0 | **0.0814** | **0.3733** |
| annealed key search, restart 1 | 0.0403 | 0.2762 |
| pre-registered selection (best score) | 0.0403 | 0.2762 |

Dev split (development, same configuration): best restart 0.0795 / 0.3766;
pre-registered selection 0.0240 / 0.2857.

Bigram-HMM EM alone (dev, oracle segmentation): best restart 0.0939 / 0.2773.

Iterated re-segmentation (no truth), dev: round 0 **0.1381 / 0.3866**, round 1
**0.1677 / 0.4064**. Synthetic homophonic control, rounds 0-2:
0.2342 / 0.4331, **0.2683 / 0.4574**, 0.2472 / 0.4507.

## 5. Controls

| control (same segmentation) | dev token / char | eval token / char |
|---|---|---|
| random key | 0.0172 / 0.2787 | 0.0193 / 0.2788 |
| frequency-matched key | 0.0798 / 0.3781 | 0.0747 / 0.3730 |
| oracle key (tables+truth, majority vote) | **0.8817 / 0.9030** | **0.8526 / 0.8859** |

- The oracle key shows what the segmentation alone costs: about 12-15 points
  below a perfect decode (vote agreement 0.95 dev / 0.93 eval).
- The q64 oracle mapping control (P1) reached 0.711 / 0.783 on the same
  split, so the metric can reach the bar.
- **Known-answer controls** (synthetic Latin sampled from the Cicero trigram
  LM, then encrypted):
  - monoalphabetic substitution: the same annealed search reaches **1.000**
    letter accuracy (frequency init 0.982);
  - full Naibbe homophonic, oracle segmentation: **0.9036 token / 0.9359
    char** - the pipeline demonstrably solves the homophonic cipher when the
    plaintext matches its LM and the segmentation is right;
  - full Naibbe homophonic, learned segmentation: 0.2342 / 0.4331 (round 0).
- **Oracle-segmentation diagnostic on dev** (tables + truth for the
  segmentation only; the mapping stays unsupervised): **0.8566 token /
  0.9030 char**.

## 6. Diagnostics: where it fails

- **The attack works when the segmentation is right.** Dev: 0.857 / 0.903
  with oracle segmentation vs 0.080 / 0.377 with the learned one. Synthetic:
  0.904 / 0.936 vs 0.234 / 0.433. The loss is concentrated in the
  unsupervised segmentation and in how fragile the joint mapping is to its
  errors: a wrong split injects a wrong state channel and a wrong letter
  pairing into the key, and the search has no way to undo it.
- **The homophone grouping is the underlying bottleneck.** Pair-matrix
  co-clustering (Hungarian alternating maximisation of the multinomial bigram
  likelihood over the 2-glyph tokens, oracle segmentation) reaches only
  ~0.62 purity for prefix and suffix glyphs against their true letters on
  dev; the pair matrix's singular values decay 80, 47, 28, 26, 25, 21, ...
  (noise floor by the 5th component), and 23-cluster k-means purity stays
  ~0.42-0.45. With ~43 occurrences per glyph the per-glyph bigram profile is
  too sparse to identify 6-way homophone groups.
- **Frequency alone explains most of the achieved accuracy.** The
  frequency-matched key gets 0.075 / 0.373 on eval, essentially the same as
  the full attack (0.081 / 0.373) without oracle segmentation.
- The three states (U/P/S) do not rescue the mapping: 38 glyph strings are
  shared between the prefix and suffix tables, so the state split does not
  decompose the key.
- Note on bookkeeping: the incremental score of the climber double-counted
  overlapping windows when a key occurred several times in a line; it was
  fixed after the pre-registered run (dev/synth comparisons above use the
  fixed version; the eval numbers are reported for the pre-registered run).
  The fix does not change the conclusion (restart 0 after the fix: 0.0804 /
  0.3725).

## 7. Verdict against the pre-registered criteria

**NOT VALIDATED.** Token accuracy 0.081 < 0.60 and character accuracy
0.373 < 0.80 on the held-out eval split. The descriptive "partial signal"
flag (char >= 0.33) is met by the best restart (0.373) but not by the
pre-registered selection (0.276). Per the pre-registration the solver is
**not applied to ZL3b-n.txt**; this negative calibration is the result.

## 8. Reproduce

```
python3 src/lexicon.py data/dev_cipher.txt data/lexicon_dev.json
python3 src/run_climb.py --cipher data/eval_cipher.txt --truth-tokens data/eval_truth_tokens.json \
  --lexicon data/lexicon_eval.json --seg-mode lexicon --restarts 3 --sweeps 100 \
  --swap-frac 0.9 --dir-alpha 0 --chi2-weight 1.0 --T0 1.0 --T1 0.02
python3 src/controls.py --cipher data/eval_cipher.txt --truth-tokens data/eval_truth_tokens.json \
  --lexicon data/lexicon_eval.json
python3 src/iterate.py --cipher data/dev_cipher.txt --truth-tokens data/dev_truth_tokens.json \
  --lexicon data/lexicon_cap150.json --rounds 2 --sweeps 60 --tag dev
```

All code in `src/`, data in `data/`, run logs in `results/`.
