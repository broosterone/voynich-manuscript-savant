# Q37 - Letters of known value from non-parallel texts, verified without tuning on the sequence

Workstream Q37, wave 18, Voynich assault, 2026-12-17. Folder: `wave18/q37/`.
Pre-registration: `PRE-REGISTRATION.md` (written before any new statistic of this wave).
No word of the manuscript is assigned a meaning anywhere.

**Résumé (FR).** Q37 reprend S126 : retrouver des lettres de valeur connue à partir de
textes non parallèles, puis les vérifier sur une suite sans régler la clé sur cette
suite. Sur le contrôle Naibbe (source A = dev, séquence B = eval, segmentation vraie
accordée), le transfert gelé de A vers B plafonne à 0,228 de précision de caractères,
et régler la clé sur B n'apporte rien (Delta = -0,0002) : l'échec vient du
sous-chiffrement homophonique, pas du réglage. L'escalier de lettres connues exige
d'en connaître plus de la moitié (modèle pré-enregistré : à 17/22, 0,594 de précision
par jeton ; à 22/22, 0,622 ; un modèle d'atomes sensible à la position abaisse le
seuil à 12/22). Le critère d'acceptation par score de LM échoue à tous les niveaux. Pour le
manuscrit aucune lettre de valeur connue n'existe ; l'invariant des 3 095 positions de
l'étude 126 est automatiquement satisfait par toute clé fixe et ne réfute que des
lectures non fixes (démonstration : 25,6 % de mots violés par un leurre contextuel).
Q37 ne peut donc pas être clos positivement à partir du texte seul : il manque une
source externe de valeurs de signes.

## Question

OPEN_QUESTIONS_MAP.md entry Q37, from `docs/PISTES.md` (Après l'étude 126) of
`alxbouchard/voynich-research`, resting on
`research/2026-12-15-la-lettre-double/RAPPORT.md`:

> **S126**: recover letters of known value from non-parallel texts, then verify them
> on a sequence without tuning the key on that sequence.

The source sentence: *"La liste des 3 095 positions permet de vérifier une lecture
proposée sous les hypothèses de l'étude. Il faudrait aussi retrouver des lettres de
valeur connue à partir de textes non parallèles, puis les vérifier sur une suite sans
régler la clé sur cette suite."*

Study 126 established that under fixed letter-per-sign, one-word-per-group and anagram
freedom, a proposed reading can be checked against the 3 095 positions where Reddy &
Knight's `C` repeats (M(cipher) <= M(plain)); it failed to derive a reliable exclusion
criterion for Hebrew. Its protocol closes: *"Aucun résultat numérique de cette étude ne
permettra de lire un mot sans une contrainte positive sur la même clé dans d'autres
passages."* Q37 asks for that positive constraint: letters of **known value** from
**non-parallel** texts, then verification on a sequence **without tuning the key on it**.

## What the protocol requires

Four stages: **R** recover key values from source text(s) not parallel to the target;
**F** freeze the key; **V** verify on the target sequence; **A** accept or reject the
reading without using the target's truth. A real decipherment must pass A blind, and R
must not read the target.

## Data

- Known-answer control: the C2 Naibbe corpus (Aulus Gellius Latin, Gutenberg #25861,
  encoded with the published Naibbe tables of Greshko 2025).
  - Source A = dev split: 287 lines, 10 266 tokens, 15 654 truth letters.
  - Target B = held-out eval split: 194 lines, 7 017 tokens, 10 650 truth letters.
  - Latin 5-gram LM (Witten-Bell): Cicero Catilinarians (Gutenberg #39355), independent
    of A and B.
  - A and B are non-parallel texts (different content, no alignment) sharing one key.
- Voynich: ZL3b-n.txt (EVA, primary), IT2a-n.txt (EVA-T, replication), GC2a-n.txt
  (v101, descriptive), paragraph-type lines only, B6 IVTFF parser.
- True glyph segmentation is granted to every Naibbe run (the diagnose.py
  reconstruction from the tables and the known token plaintext): 0 unresolved tokens
  in dev and eval, 333 atom strings. This is deliberately generous; C2 already showed
  segmentation is not the bottleneck (F1 0.716).

## Method (pre-registered in `PRE-REGISTRATION.md`)

- **T1 - frozen transfer**: recover q on A (2 restarts x 8 EM rounds, alpha 0.2, best
  restart by A's 5-gram score), freeze, decode B once. Metrics: character accuracy
  (Levenshtein matched / truth letters) and token accuracy (exact token match), as in C2.
- **T2 - tuning inflation**: same budget but EM runs on B itself; Delta = char(T2) - char(T1).
- **T3 - oracle staircase**: k known letters (the k most frequent LM letters of the
  effective alphabet), all their homophones clamped one-hot after every M-step; the
  rest learned from A; freeze; decode B. k in {0, 3, 6, 9, 12, 17, 23}.
- **T4 - acceptance without truth**: at k in {0, 6, 12, 17}, the candidate key (one-hot
  argmax) against 20 decoy keys obtained by permuting the unclamped glyph labels
  (seed 20261217); each key decodes B and is scored by the 5-gram LM. Acceptance is
  valid iff the candidate ranks 1st and beats the best decoy by >= 0.05 nats/letter.
- **V1 - the S126 invariant**: repeated-sign statistics of ZL/IT/GC and the logical
  status of the M(cipher) <= M(plain) check for fixed keys.

## Results

### T1 - frozen transfer from A to B

| run | char accuracy | token accuracy | LM nats/letter |
|---|---:|---:|---:|
| frozen key from A (2 restarts, best) | **0.2277** | **0.0359** | -2.8377 |
| tuned on B (C2 published, eval) | 0.2278 | 0.0355 | -2.8377 |

No usable transfer (pre-registered bar: partial signal at char >= 0.33; validation at
token >= 0.60 and char >= 0.80). The frozen key lands within 0.0001 of C2's tuned
number: the recovered mapping is a frequency-like attractor, not a key.

### T2 - tuning inflation

Delta = char = **-0.0002** (token accuracy identical). The pre-registered P2
(Delta >= 0.05) is **refuted**: tuning the key on the very sequence it is verified on
buys nothing here. The S126 worry (a key tuned on its verification sequence) is not
what fails on this control - the homophonic mapping itself is (C2: even true
segmentation reaches only 0.052 token accuracy).

### T3 - oracle staircase (letters of known value)

| k known letters | clamped atoms / 333 | char acc | token acc |
|---:|---:|---:|---:|
| 0 | 0 | 0.1272 | 0.0298 |
| 3 (e,i,u) | 42 | 0.2970 | 0.1739 |
| 6 | 80 | 0.4461 | 0.3258 |
| 9 | 112 | 0.5520 | 0.4374 |
| 12 | 148 | 0.6146 | 0.4992 |
| 17 | 219 | 0.6954 | 0.5944 |
| 23 (= all 22 present letters) | 284 | 0.7184 | 0.6222 |

k* (char >= 0.80) = **none**; k** (token >= 0.60) = **only at the top** (0.6222 at
k = 23; 0.5944 at 17). P3 (k* > 12 and k** > 12) is **confirmed** in the
pre-registered model. The effective alphabet observed in the truth is 22 letters
(z does not occur in Gellius), not the 23 of the registered upper bound; k = 23
therefore means "all letters known". The k = 0 row (char 0.127) uses one
frequency-initialised restart, while T1 keeps the best of two restarts (the random
restart reached 0.228): at k = 0 the result has large restart variance.

The ceiling at k = 23 is a limitation of the atom model, not of the protocol: 43 glyph
strings are associated with more than one letter because the model identifies a
prefix glyph and a suffix glyph with the same string, so 49 atoms cannot be clamped
even with every letter known.

**Exploratory diagnostic (not pre-registered, added after the confirmatory results;
it cannot change any verdict).** Re-running the same staircase with *position-aware*
atom identity (a prefix glyph and a suffix glyph of the same string are different
atoms; 11 multi-letter atoms remain instead of 43):

| k | 12 | 17 | 23 |
|---|---:|---:|---:|
| char accuracy | 0.813 | 0.912 | 0.939 |
| token accuracy | 0.723 | 0.868 | 0.908 |

With the better atom model the C2 bar (token >= 0.60, char >= 0.80) is already met at
k = 12, i.e. slightly more than half of the 22-letter alphabet. The exact crossing is
therefore **model-dependent**; the robust statement across both models is that **on
the order of half of the alphabet, and not a handful of letters, must be known
externally before held-out verification is informative.**

### T4 - acceptance without truth

| k | candidate rank / 21 | margin (nats/letter) | valid |
|---:|---:|---:|---|
| 0 | 1 | +0.011 | no |
| 6 | 3 | -0.054 | no |
| 12 | 5 | -0.067 | no |
| 17 | 8 | -0.031 | no |

P4 was "invalid at 0, valid at 17": the first half is confirmed, the second is
**refuted**. The LM score does not identify the candidate key even when 17 of 22
letters are externally known; several decoys decode B with a better Latin score. In
this control the accept/reject stage A has no power - LM likelihood is not a
substitute for truth.

### V1 - the S126 invariant on the Voynich

| corpus | words | signs | M (= top-sign share, study statistic) | words with any repeated sign | fixed-key violations | violations under a position-parity decoy |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 34 780 | 31 | 0.1308 (e) | 0.3648 | **0** | 0.2559 |
| IT | 34 411 | 27 | 0.1323 (e) | 0.3740 | **0** | 0.2595 |
| GC | 36 658 | 133 | 0.0641 (o) | 0.1652 | **0** | 0.0858 |

The top-sign shares differ from the study's 17.59 % on Reddy's transcription because
the sign inventories differ (Reddy's `C` vs EVA multigraphs); the statistic is
descriptive and inventory-dependent, as study 126 itself notes.

Logical status, verified numerically: for **any fixed key** f (a function from signs
to letters, homophones allowed), a word with a repeated sign maps to a word with a
repeated letter, hence M(plain) >= M(cipher) automatically. The 3 095-position check
can therefore only refute readings that are *not* fixed keys (context-dependent
values) or that change the grouping: a decoy whose letter depends on position parity
violates it in a quarter of ZL words. It cannot choose between fixed keys - which is
exactly what Q37 needs and what it cannot supply.

## Predictions - honest scoreboard

| id | prediction | observed | verdict |
|---|---|---|---|
| P1 | T1 char < 0.33 | 0.2277 | confirmed |
| P2 | T2 - T1 >= 0.05 | -0.0002 | **refuted** |
| P3 | k* > 12 and k** > 12 | k* none, k** = 23 (pre-registered model); exploratory position-aware: both met at k = 12 | confirmed, exact k model-dependent |
| P4 | acceptance invalid at 0, valid at 17 | invalid at both (rank 1 / 8) | half: **refuted at 17** |

## Interpretation

**What is established.**

1. The S126 protocol is well defined and was executed end to end on a known-answer
   control: recover on A, freeze, verify on B, decide without truth.
2. Its recovery stage fails on Naibbe: the frozen key transfers no usable accuracy
   (0.228 char), and tuning on the target does not improve it. The bottleneck is the
   homophonic many-to-one mapping, not overfitting (reproduces and sharpens C2).
3. If letters of known value are supplied externally, held-out verification becomes
   informative only when **on the order of half** the alphabet is known: in the
   pre-registered position-blind model, 17/22 known gives token 0.594 (below the C2
   bar) and all 22 known gives 0.622; in the exploratory position-aware model, 12/22
   already gives 0.723 token / 0.813 char. A few known letters are not enough in any
   model.
4. The accept/reject stage fails: the Latin LM score prefers wrong keys to the
   partially known candidate at every registered level.

**What is missing, and why no further progress is possible from text alone.**

The Voynich manuscript has **no letters of known value**: no gloss, no bilingual, no
verified alphabet; the label and zodiac tests of this project (B2, B3, B4) found no
verified sign value, and the documentary archive (A1-A4) contains no key. Therefore
stage R has no input for the manuscript (k = 0), and any value recovered from the
manuscript itself would be tuned on the very sequence it is verified on - the
circularity S126 excludes by construction. The only remaining check that needs no
known values, the repeated-letter invariant, is automatically satisfied by every
fixed key (V1) and cannot select among them.

Consequently Q37 **cannot be closed positively from text alone**. It closes with a
negative answer and a quantified requirement: an external anchor must supply values
for **more than half of the signs** before held-out verification could even reach the
C2 acceptance bar, and no acceptance statistic tested here can decide the result
without truth. This matches the project's B1-B6 standing unknowns: the language, the
function of the units, the status of spaces, the presence of a message and the coding
mechanism all remain unknown; Q37 adds that verification without external values is
not possible.

## Limitations

- One known cipher (Naibbe) and one solver; the staircase is capped by the
  position-blind atom model (49 atoms unclampable at full knowledge).
- The decoy test uses 20 permutations and one pre-registered margin; a different
  decoy family could change the rank distribution, not the direction (no rank 1).
- Dev and eval come from the same Latin author; "non-parallel" holds (no alignment)
  but the texts are stylistically close.
- V1's M values depend on the sign inventory (EVA multigraphs as single signs);
  they are descriptive, not a language test.

## Verdict on Q37

- **Repo state**: open. **Our status after this wave**: partial, documented negative
  for the manuscript - the protocol's requirements are quantified, the missing piece
  is identified (external known-value letters), and no text-only route to it exists.
- What would reopen it: an external anchor (a datable gloss, a bilingual, a named
  alphabet, or an illustrated model identified on external evidence) giving verified
  values for on the order of half or more of the signs, plus an acceptance criterion
  that beats LM score.

## Reproduce

```
python3 src/run_experiments.py        # T1-T4 -> data/results/experiments.json (~128 s)
python3 src/run_invariant.py          # V1   -> data/results/invariant.json
python3 src/explore_position_atoms.py # exploratory -> data/results/exploratory_position_atoms.json
```

## Files

- `PRE-REGISTRATION.md` - design and thresholds, written before results.
- `src/solver.py` - C2 solver (copied, unchanged), `src/ivtff.py` - B6 parser (copied).
- `src/run_experiments.py`, `src/run_invariant.py`, `src/explore_position_atoms.py`.
- `data/` - C2 calibration inputs, Naibbe tables; `data/results/` - experiments.json,
  invariant.json, exploratory_position_atoms.json, run.log.
