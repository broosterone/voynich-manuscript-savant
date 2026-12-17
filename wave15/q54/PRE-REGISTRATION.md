# PRE-REGISTRATION - Q54: can a more powerful design test the whole-word and three-piece cuts?

Date: 2026-12-16, written after the cut audit (data/cuts_audit.json) and before any
HMM marginal likelihood was computed. Folder: wave15/q54/.

## Question and family

The Codex study of 2026-12-13 ("autres decoupages") tests three ways of cutting a word
into units that would each stand for a letter: whole word, three pieces (MDL), composed
signs. Only composed signs reached power. The two powerless cuts are the object of Q54.

Family tested here, for one cut and one language: there exists a map from piece types to
letters of the language such that the piece sequence is a homophonic encoding of a
natural-language letter sequence. Many piece types may stand for the same letter
(homophones); a piece type stands for one letter everywhere.

## Why this design should be more powerful than the Codex solver

The Codex pipeline (a) drops pieces seen fewer than 20 times, (b) needs windows of five
consecutive known pieces for its order-5 LM, (c) optimises a discrete key by annealing.
On the whole-word cut of section B this leaves ~357 order-5 windows in the held-out
blocks (audit), against ~1510 for the powered two-piece cut. The design below instead
(a) uses every piece, (b) marginalises exactly over the unknown letter sequence with a
forward algorithm, (c) optimises emission distributions by EM instead of a discrete key.
It is the exact-marginalisation version of the same family hypothesis.

## Model

- Latent states: the 22 letters a b c d e f g h i l m n o p q r s t u x y z (Codex letter
  set after normalisation).
- Transitions: fixed letter bigram matrix from Caesar, De Bello Gallico I-IV
  (wave2/e1-bounds/data/latin_pg218.txt, normalised with the Codex normaliser),
  add-0.5 smoothing. Initial distribution: the same corpus's letter unigram.
- Emissions: for each piece type w, a categorical distribution theta_w over the 22
  letters, Dirichlet prior alpha = 0.1 (main), alpha in {0.1, 0.5} as sensitivity.
- H1 = 22 states with the Latin transitions; H0 = 1 state (unigram word model) with a
  Dirichlet(0.5) prior over piece types.
- Estimation: MAP-EM (Baum-Welch), 30 iterations, 5 restarts (seeds 1-5), keep the
  restart with the best training marginal likelihood.
- Blocks: pages flattened by lines of 10 and split exactly as the Codex study
  (blocks with index % 5 == 4 are held out). Words of the Voynich are read from the
  shared ZL3b-n.txt with the Codex reader.
- Score: held-out log marginal likelihood per piece, restricted to test pieces whose
  type occurred in the training blocks (unseen types carry no key information and are
  dropped from both H0 and H1). Gain = (LL1 - LL0) / N_test / ln 2, in bits per piece.

## Witness and controls

- Paired witness: exactly the Codex construction (research/2026-12-13-autres-decoupages,
  decoupages.fabriquer), with the B-section inventory and frequencies of ZL3b-n.txt, the
  Latin plaintext of Pliny the Elder, Natural History book XVI (local copy
  wave5/c7-ciphers/data/nathist_book16.txt), and the Caesar letter unigram in place of
  latin.bin (which is not available here).
- Positive control of the implementation: the composed-signs cut, whose Codex witness is
  read at 99.8%. If the HMM does not recover it, the implementation is at fault, not the
  cut.
- Negative controls: witness shuffled within blocks (3 seeds); Voynich shuffled within
  blocks (3 seeds).
- Diagnostic: posterior letter accuracy of the witness on held-out pieces, against the
  known witness letters.

## Pre-registered power gate and decision

A cut has power only if, for the B section in Latin:
  witness gain >= 0.10 bits per piece  AND  witness letter accuracy >= 0.50.
If the gate fails, the cut is declared powerless and the Voynich is not scored.

If the gate passes, the family is REJECTED for that cut, section and language when
  Voynich gain < 0.5 x witness gain;
it is COMPATIBLE when Voynich gain >= 0.5 x witness gain (the Codex half rule).

## Scope and limits fixed in advance

- One language (Latin) for the decision; Italian is not run unless the Latin witness shows power.
- The three-piece cut is run only if its witness passes the gate; the same rule applies.
- The HMM is an approximation of the family (letter bigrams only, fixed Latin
  transitions); a rejection is a rejection of the family under this language model.
- The witness plaintext is Pliny 16, the LM is Caesar: different authors, as in the
  Codex study (Columella/Pliny plaintext, Latin model).
