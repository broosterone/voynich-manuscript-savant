# Pre-registration - Q37 (S126): recover letters of known value from non-parallel texts, verify without tuning the key on the target sequence

Written 2026-12-17 by workstream Q37 (wave 18), before any new statistic of this
wave was computed. Prior published results (wave2/c2-solver REPORT.md, study 126
of alxbouchard/voynich-research, OPEN_QUESTIONS_MAP.md) are cited as context,
not as new results.

## Question (verbatim source)

docs/PISTES.md, "Apres l'etude 126": *"La liste des 3 095 positions permet de
verifier une lecture proposee sous les hypotheses de l'etude. Il faudrait aussi
retrouver des lettres de valeur connue a partir de textes non paralleles, puis
les verifier sur une suite sans regler la cle sur cette suite."*

English: recover letters of known value from non-parallel texts, then verify
them on a sequence without tuning the key on that sequence.

## What is being tested

The protocol has four stages: **R** recover a key from source text(s) that are
not parallel to the target; **F** freeze the key; **V** verify it on the target
sequence; **A** accept or reject the reading without using target truth. This
wave measures each stage on a known-answer control and then states what the
Voynich can and cannot supply. No word of the manuscript is assigned a meaning.

## Data

- C2 Naibbe control (wave2/c2-solver/data, copied read-only into data/):
  Aulus Gellius Latin (Gutenberg #25861), Naibbe-encoded with the published
  tables (wave1/c1-naibbe/data/naibbe_tables.csv), seed 20261216.
  - **Source A** = dev split: 287 lines, 10,266 tokens, 15,654 plaintext letters.
  - **Target B** = held-out eval split: 194 lines, 7,017 tokens, 10,650 letters.
  - Latin 5-gram LM: Cicero Catilinarians (Gutenberg #39355), independent of
    both A and B.
  - A and B are non-parallel texts (different Latin content, no alignment);
    they share the same encoder key.
- Voynich transcriptions (shared read-only, tmp/voynich-2026-12-16/):
  ZL3b-n.txt (EVA, primary), IT2a-n.txt (EVA-T, replication), GC2a-n.txt
  (v101, descriptive). Parsed with the B6 IVTFF parser (copied to src/).

## Segmentation

All Naibbe runs use the **true glyph segmentation** reconstructed per token
from the published tables and the known 1-2 letter token plaintext (the
diagnose.py method). This is deliberately generous to the protocol: it
isolates key recovery and verification from segmentation, which C2 already
showed is not the main bottleneck (F1 0.716).

## Experiments and fixed budgets

Common EM settings: alpha = 0.2, Witten-Bell trigram Viterbi decode inside EM,
5-gram full LM score for restart selection, seed 20261216.

### T1 - frozen transfer (R -> F -> V)
- Recover q on A: 2 restarts (frequency init + 1 random), 8 EM rounds each,
  best restart by A's 5-gram LM score.
- Freeze q; decode B once (Viterbi with q, no update, no re-tuning on B).
- Metrics on B: character accuracy (Levenshtein matched / truth letters) and
  token accuracy (exact token match), as defined in C2's solver.py.
- Classification (same bars as C2): **validated** if token >= 0.60 and char
  >= 0.80; **partial signal** if char >= 0.33; else **no usable transfer**.
- Pre-registered prediction P1: char < 0.33 (no usable transfer), because C2's
  tuned run reached only 0.228.

### T2 - tuning inflation
- Same budget as T1, but EM runs on B itself (2 restarts x 8 rounds).
- Statistic Delta = char(B tuned) - char(B frozen). **Tuning advantage** if
  Delta >= 0.05.
- Pre-registered prediction P2: Delta >= 0.05.

### T3 - oracle staircase (letters of known value)
- k known letters, k in {0, 3, 6, 9, 12, 17, 23}, where the 23 is the number of
  distinct letters after the Naibbe normalization (J->I, K->C, W->UU).
  The k known letters are the k most frequent letters of the Latin LM restricted
  to that alphabet (deterministic; frequency order fixed from the LM corpus).
- A letter is known when every glyph associated with it in A is clamped to a
  one-hot distribution on that letter after every M-step (perfect external
  knowledge, including which glyphs are its homophones).
- Remaining glyphs: frequency init, EM on A, 1 restart x 8 rounds.
- Freeze; decode B; report char and token accuracy per k.
- k* = smallest registered k with char >= 0.80; k** = smallest with token
  >= 0.60; if non-monotone, all crossings are reported.
- Pre-registered prediction P3: k* > 12 and k** > 12 (more than half of the
  alphabet must be known before held-out verification is informative).

### T4 - acceptance without truth
- At k in {0, 6, 12, 17}: candidate key = one-hot argmax of the frozen q.
  20 decoy keys = the unclamped glyphs' letter labels randomly permuted
  (seed 20261217), same one-hot form.
- Decode B with each of the 21 keys; score each decoded text with the full
  5-gram LM (nats per letter).
- **Acceptance valid** iff the candidate ranks 1st and beats the best decoy by
  >= 0.05 nats/letter.
- Pre-registered prediction P4: acceptance invalid at k = 0, valid at k = 17.

### V1 - the S126 repeated-letter invariant on the Voynich
- Paragraph-type lines, clean tokens (B6 normalisation) of ZL and IT; GC
  descriptive only.
- Report, per transcription: the most repeated sign, the share of words in
  which it repeats (the study's 17.59 % statistic), and the share of words with
  at least one repeated sign.
- Formal check to be verified numerically: under the study's hypotheses (one
  fixed letter per sign, one word per written group), *any* fixed key
  automatically satisfies "a word with a repeated sign has a repeated letter".
  Hence the 3,095-position list can only refute readings that are not fixed
  keys (context-dependent values) or that change the grouping. Demonstration:
  identity key vs a context-dependent decoy key on the same words.
- No new threshold: this is an exact logical statement plus descriptive counts.

### V2 - known-value letters available for the Voynich
- Documentary/textual state only, no new computation: no gloss, no bilingual,
  no verified sign values exist (B1-B6 unknowns; A1-A4 archives; B2/B4 label
  tests found no verified value). Therefore k = 0 for the manuscript.

## Verdict rules (fixed before results)

- Q37 is **closed positively** only if T1 is validated (token >= 0.60 and char
  >= 0.80). In that case the protocol would be executable and a Voynich
  application could be designed.
- Otherwise Q37 is **not closable positively from text alone**; the report must
  state exactly what is missing (external known-value letters), what was
  established instead (T1-T4, V1), and why no further progress is possible from
  text alone (any value recovered from the target sequence itself would be
  tuned on it, violating the S126 requirement).
- Honest negative reporting: every prediction P1-P4 is reported as confirmed or
  refuted, with the observed numbers.

## Reproduction

Scripts in src/, data in data/, outputs in data/results_*. Python 3.14.4,
numpy 2.4.2, 8 cores.
