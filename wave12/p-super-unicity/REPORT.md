# REPORT - P super-unicity

Workstream **P super-unicity**, wave 12, Voynich assault, 2026-12-16.
Folder: `wave12/p-super-unicity/`. Pre-registration: `PRE-REGISTRATION.md`.

## Question

Is a given ciphertext uniquely decodable under a candidate cipher model - for
all plaintexts of a bounded length - and what does that say about the
homophonic/verbose cipher family used in the Voynich literature? This is the
minimal, combinatorial part of the "super-unicity transducer" gap recorded in
PR #8.

## Source

PR #8 (JF10R/voynich-research -> alxbouchard/voynich-research,
<https://api.github.com/repos/alxbouchard/voynich-research/pulls/8>, open,
2026-12-15). Its body summarises `exp15`: a GPU asynchronous super-unicity
transducer (Skip-PPMI + Gromov-Wasserstein, 2-phase EM annealing; homophones
H up to 16, 30 % nulls, 20 % contractions, Alberti 4 registers, Volvelle 17
phases) that pierced 12/18 planted regimes but returned 0 validated
candidates above `NEG_CTRL_SKIP_MARKOV` on ZL + IT. PR #8's own claim is
`strict_gate_passes = 0`: no decipherment. The linked code is
`JF10R/voynich` commit `648004d` (`exp15_super_unicity_transducer.py`);
our formalisation is independent and much simpler.

## Data

- `wave1/c1-naibbe/data/` (read-only): `naibbe_tables.csv` (414 code/glyph
  rows: 6 tables x 23 letters x 3 states), `naibbe_ciphertext.txt` and
  `naibbe_plaintext_respaced.txt` (token-aligned, 11 554 tokens each; the
  ciphertext was produced in wave 1 by our reimplementation of Greshko's
  Naibbe cipher from Latin, Caesar, Gallic Wars).
- `ZL3b-n.txt` (read-only shared transcription): 41 553 word tokens,
  25 distinct EVA letter types.
- No other corpus, no images, no network data beyond PR #8's text.

## Method

A cipher model is a finite-state transducer from plaintext symbols to
ciphertext strings. **L-super-unic** means: no two distinct plaintexts
p1 != p2 with |p1|, |p2| <= L share a ciphertext. This is unique
decipherability restricted to length L. A witness extends to all larger L,
so a bounded run certifies bounded unicity only. The check is a BFS in the
product of the transducer with itself, synchronised on the emitted
ciphertext (implementation and normal form: `src/super_unicity.py`).
For a fixed ciphertext, the same machinery enumerates the distinct plaintexts
of length <= L that decode to it.

Caps fixed in advance: 2 000 000 nodes per witness search, pending buffer 32;
500 000 nodes per ciphertext decoding, plaintext cap 200 (Naibbe) / 50 (ZL).

No language model is used: the criterion is purely combinatorial. This is
deliberately weaker than `exp15` (which scores decodings with a PPMI/LM
objective) but has exact answers and no tuning.

## Results

### E1 - calibration on codes with known answers

| case | model | expected | product | brute force (<= 4) |
|---|---|---|---|---|
| C0 | prefix code a->0, b->10, c->11 | no witness <= 6 | none | none |
| C1 | a->0, b->01, c->10 | L* = 2 | 2 (`ac` vs `ba` = 010) | 2 |
| C2 | a->0, b->01, c->011 | L* = 3 (pre-registered) | none | none |
| C3 | homophonic a->{0,1}, b->{1,2} | L* = 1 | 1 | 1 |
| C4 | homophonic a->{0,1}, b->{2,3} | no witness <= 6 | none | none |
| C5 | substitution a->0, b->1, c->2 | no witness <= 6 | none | none |
| C2b (post-hoc) | a->0, b->1, c->001 | L* = 3 | 3 (`aab` vs `c` = 001) | 3 |

5/6 pre-registered cases match. **C2 deviated**: `{0, 01, 011}` is in fact
uniquely decodable (the pre-registered "bc vs bac" witness was an arithmetic
error - 01011 vs 010011); the product check and the independent brute force
agree. A genuine delayed-witness code was then added **post-hoc** (C2b):
it shows no witness at L = 2 and a witness at L = 3, which is exactly the
"sufficient length" control the pre-registration wanted. The deviation is
recorded in `data/calibration.json`. The check agrees with brute force on
every case.

### E2 - Naibbe ciphertext

**E2a, model level (pre-registered, character-level family).** Predicted
L* = 2; observed **L* = 2** (witness: plaintext `a` vs `db`, both encrypting
to `ol`: `ol` is a unigram glyph of `a`, and `db` is the prefix of `d`
plus the suffix of `b`). Match.

**E2b, ciphertext level (pre-registered, spaces removed, 100 windows).**

| w (tokens) | unique fraction | true plaintext present | truncated at 200 | median decodings | min-max |
|---|---|---|---|---|---|
| 4 | 0.00 | 1.00 | 0.35 | 106 | 6-200 |
| 6 | 0.00 | 1.00 | 0.90 | 200 | 8-200 |

Prediction for w = 6 was >= 90 % unique: **FAIL** (0 %). The validity
requirement (true plaintext present in every window) is met. Even the
untruncated windows have 6-8 decodings minimum, so the character-level
reading of this ciphertext is decisively non-unique.

**Exploratory token-level analysis (not pre-registered).** The actual file is
space-separated and the reference decoder reads it token by token; each token
is a unigram glyph or a prefix+suffix concatenation. Under that model:
5 007 / 11 554 ciphertext tokens (43.3 %) have more than one reading
(6 547 tokens 1 reading, 4 541 two, 466 three); model level L* = 2 (e.g.
`ol` reads `a` or `db`). Windows: w = 4 unique 12 %, median 4 decodings
(max 24); w = 6 unique 3 %, median 8 (max 96); true plaintext present 100 %.
So the token-level ciphertext is *less* ambiguous than the character-level
reading but still not super-unic.

### E3 - ZL

**E3a, inventory feasibility (pre-registered).** ZL has G = 25 EVA letter
types. A disjoint homophonic model with P plaintext letters and H homophones
each is L = 1-super-unic only if P*H <= G:

| case | P | H | P*H | feasible | observed |
|---|---|---|---|---|---|
| P23_H1 | 23 | 1 | 23 | yes | no witness <= 6 |
| P23_H2 | 23 | 2 | 46 | no | L* = 1 |
| P26_H1 | 26 | 1 | 26 | no | L* = 1 |

All three match the prediction. Consequence: over the ZL EVA inventory, any
homophonic model with 2+ homophones per letter, or with a 26-letter plaintext
alphabet, is necessarily ambiguous at plaintext length 1 - super-unicity is
impossible for it, independently of any decipherment attempt.

**E3b, ZL words under the Naibbe family (pre-registered gate).** 200 distinct
word types (first appearance, length <= 8): coverage **83 %** (>= 50 % gate,
so the test is meaningful). Among segmentable types: ambiguous fraction
**57.8 %**, median **2** decodings, max 9. The pre-registered predictions
(>= 90 % ambiguous, median >= 10) are **not confirmed**: ZL words are more
constrained under the Naibbe family than expected, though most still admit
several plaintexts (e.g. `ykal` -> `in`/`oin`, `or` -> `a`/`dc`).

## Summary of pre-registered outcomes

| id | prediction | outcome |
|---|---|---|
| E1 | 6/6 calibration cases | 5/6 (C2 hand error, documented; post-hoc C2b verified) |
| E2a | Naibbe model L* = 2 | confirmed |
| E2b | >= 90 % unique at w = 6 | refuted (0 %) |
| E3a | feasibility rules | confirmed (3/3) |
| E3b | >= 90 % ambiguous, median >= 10 | refuted (57.8 %, median 2) |

## Limitations

- **Bounded L.** The check can never prove global unique decipherability; it
  certifies up to a fixed plaintext length. All negative ("no witness")
  statements are bounded by L_max = 6 (calibration, ZL inventory).
- **Caps.** Character-level Naibbe windows hit the plaintext cap (35 % at
  w = 4, 90 % at w = 6): the reported counts are lower bounds there. This does
  not affect the FAIL verdict (untruncated windows already have 6-8 decodings).
- **No language model.** We ask whether *any* plaintext is consistent, not
  whether a plausible one is. This is why the character-level Naibbe reading
  is so ambiguous; a language model would prune many decodings. It also means
  our criterion is stricter than `exp15`'s likelihood-based gate.
- **Character-level formalisation.** Spaces in the Naibbe file are formatting;
  the encoder's own ambiguity check is character-level, but the reference
  decoder uses token boundaries. Both readings are reported (E2b and the
  exploratory token analysis).
- **Naibbe tables trusted** as published (MIT-licensed, Greshko 2025); ZL
  read as a flat character stream, ignoring uncertain readings and page
  metadata.
- **C2 deviation** and the **post-hoc C2b** are deviations from the
  pre-registration; they are reported, not hidden.

## Next test

Extend the criterion from "consistent plaintext exists" to "consistent
plaintext passes a language model", i.e. compute for a Naibbe or generic
homophonic ciphertext the number of decodings that survive an n-gram filter of
Latin/Italian - that is the minimal bridge to `exp15`'s super-unicity
frontier. Second: run the same bounded check on IT and GC transcriptions and
on the Voynich words' segmentability under alternative verbose-cipher models
(Timm, Rugg) to see whether the 57.8 % ambiguity is Naibbe-specific.

---

## Resume (francais)

**Question.** Etant donne un modele de chiffrement, un texte chiffre est-il
decodable de facon unique pour tous les clairs de longueur bornee
(critere de super-unicite / transducteur) ? **Source.** PR #8 du depot
`alxbouchard/voynich-research`, qui resume `exp15` (transducteur
super-unicite GPU ; 12/18 regimes plantes, 0 candidat valide sur ZL/IT).
**Donnees.** Ciphertext Naibbe et tables de wave1 (11 554 jetons), ZL3b-n.txt
(41 553 mots, 25 lettres EVA). **Methode.** Produit du transducteur avec
lui-meme synchronise sur la sortie ; aucun modele de langue ; seuils et cas de
calibration pre-enregistres. **Resultats.** Calibration : 5/6 cas
pre-enregistres conformes (C2 etait une erreur d'analyse de ma part, documentee ;
un cas retardataire post-hoc verifie a L* = 3). Naibbe : L* = 2 au niveau du
modele (predit), et 0 % de fenetres a decodage unique au niveau des caracteres
(medianne 106-200 clairs, verite toujours presente) ; au niveau des jetons,
43,3 % des jetons sont ambigus et seulement 3-12 % des fenetres sont uniques.
ZL : sur 25 glyphes, tout modele homophonique avec 2 homophones par lettre (ou
26 lettres) est ambigu des la longueur 1 ; 200 types de mots ZL sont
segmentables a 83 % sous la famille Naibbe, avec 57,8 % d'ambiguite (medianne 2
clairs) - moins que predit. **Limites.** Longueur bornee (jamais de preuve
globale), plafonds de recherche, pas de modele de langue, tables Naibbe faites
confiance. **Prochain test.** Ajouter un filtre n-grammes de langue aux clairs
admissibles pour rejoindre la frontiere de super-unicite d'`exp15`, et refaire
le test sur IT/GC.
