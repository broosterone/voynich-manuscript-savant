# Q53 - Message-or-generator test in Italian and other languages

Workstream Q53, wave 20, Voynich assault, 2026-12-17. Folder: `wave20/q53/`.
Pre-registration: `PRE-REGISTRATION.md` (saved before any statistic of this workstream was
computed, with Addendum A on input sizes added before the runs).
No word is assigned a meaning anywhere in this report; a matched control is a known plaintext,
not a translation of the manuscript.

## Résumé (français)

La question Q53 demande de refaire le test « message ou générateur » en italien avec un modèle
de lettres construit sur plusieurs auteurs, après avoir vérifié la puissance sur le témoin
apparié. Le dépôt Codex a déjà exécuté exactement cette demande : avec un modèle italien de
9,5 millions de lettres et six auteurs, le témoin apparié des pages B n'est toujours pas lu
(26,5 % de mots exacts parmi les mots lus) et le Voynich n'a donc pas été testé. Nous le
vérifions indépendamment sur ZL B avec un plan 2x2 (deux textes clairs, deux modèles) : le
témoin apparié est lu à 93,2 % en latin (reproduction du 93,1 % publié) mais à 51,5 % seulement
en italien, même avec un modèle et un texte du même auteur. Les modèles latin et italien ont
pourtant la même entropie croisée hors échantillon (2,56 bits). La limite n'est donc pas la
taille du modèle italien : ajouter des auteurs ne peut pas donner la puissance ; il faudrait
changer le solveur ou la segmentation. Q53 ne peut pas être fermée positivement à partir du
texte seul.

## Question and sources

Q53 (map, verbatim): "Message-or-generator test: redo it in Italian and other languages with a
letter model built on several authors, after checking power on the matched control."
Source: `docs/PISTES.md` ("Pistes des 8 et 9 décembre", Codex repo
`alxbouchard/voynich-research`), which says: *"Refaire le test en italien et dans d'autres
langues avec un modèle de lettres construit sur plusieurs auteurs. Vérifier d'abord, sur le
témoin apparié, que le test a de la puissance."*

Files read (all in `data/codex/`, hashes in `data/input_hashes.txt`):

- `PISTES.md`, `codex_message_or_generator_RAPPORT.md` (the Codex study report),
- `PUISSANCE.json`, `TEMOIN_APPARIE.json`, `TEMOIN_APPARIE_ITALIEN2.json`, `SOURCES_ITALIEN.json`,
- the study code: `commun.py`, `essai.py`, `modele_langue.py`, `temoin_apparie.py`, `puissance.py`,
  `executer.py`, `calibrer.py`, `solveur.cpp`.

Our wave reports read: `wave3/c4-battery` (the partial work listed on the map; Italian prose
among the C4 controls), `wave2/e3-replication` (neighbour-MI replication of the same Codex
study family), `wave10/p-hmm-gain` (a letter/word model gain test). None of them runs a
letter-model solver on a matched control; C4 is a 10-feature fingerprint, not a power test.

## R1 - What the Codex repo already establishes

The Codex study (8 December 2026) tests one family: each Voynich word notes one or two letters
of a Latin or Italian text (Naibbe-style, without the tables). A simulated-annealing solver
assigns letters to the segmented symbols; the key is fitted on 4 blocks out of 5 and applied
unchanged to the fifth; the measure is bits/letter on the held-out block and the order gain
(what is lost when words are shuffled inside each block).

Published stages, in the study's own numbers:

1. **Calibration** (Naibbe ciphertexts of Pliny/Columella/Dante, tables withheld): 95.8-96.3 %
   exact words. The solver distinguishes the right language from the wrong one.
2. **First passage on the Voynich**: no combination passed the criterion, but the check was
   underpowered: 14.5-18.6 letters per symbol for the Voynich against ~80-100 in the controls.
3. **Power check** (`PUISSANCE.json`): true Naibbe messages shortened to 16-44 letters per
   symbol are no longer read (0.15-18.3 % exact words) - see the R3 table.
4. **Second passage** with a matched control (a known text enciphered with the exact symbol
   inventory and frequencies of a Voynich section) and a threshold (symbols seen < 20 times
   treated as unreadable). Only the B section with the **Latin** model has demonstrated power:
   the matched control is read at **93.1 %** exact words among words read. The Voynich itself
   gives 5.34 bits and an order gain of 0.10, so the family is rejected for B in Latin.
5. **The Italian matched control is not read**: 27.8 % (Dante-only model), and, after the
   follow-up Q53 asks for, **26.5 % with a 9.5 M-letter six-author model** (A pages: 14.5 %).
   The study therefore did not run the Voynich with that model: no power, no conclusion.
6. The study itself notes the caveats: threshold and matched control were added after the
   first passage, and the reserved blocks are not unseen pages.

So the literal request of Q53 - a multi-author letter model, power checked first on the
matched control - has already been executed by the Codex project, and the power check failed.
The only remaining way to close Q53 would be to show that some multi-author model does give
power, or to explain why none can.

## R2 - Independent check: 2x2 on ZL B (our computation, this wave)

**Design** (fixed in `PRE-REGISTRATION.md` + Addendum A; all code in `src/`). We rebuild the
matched-control design on the B pages of ZL with our own held-out prose texts:

- Latin: Caesar, *De Bello Gallico* (`wave2/e1-bounds/data/latin_pg218.txt`);
- Italian: Manzoni, *I promessi sposi* (`wave3/c4-battery/data/pg45334_raw.txt`).

For each language, an order-5 22-letter model is trained on the first 70 % of the text and the
matched-control plaintext is the first 120,000 normalised letters of the last 30 % (disjoint).
The control is built with the Codex `fabriquer()` on the B section (10-line blocks, 4 train /
1 test), seed 20261208, homophones allocated from the frequency of the section's symbols and
the unigram of the model used to decode. The unmodified Codex solver runs with 6 seeds, 1000
sweeps, lambda 2, T0 400, T1 5, threshold 20. The four cells are the 2 plaintexts x 2 models,
each with one shuffled control for the order gain.

**Results** (exact words among words read; power criterion fixed in advance: >= 80 %):

| plaintext | letter model | exact / read | all known (exact / all) | test bits | train bits | order gain |
|---|---|---:|---:|---:|---:|---:|
| Latin (Caesar) | **Latin** | **93.2 %** | 70.9 % | 3.30 | 3.23 | +0.19 |
| Latin (Caesar) | Italian | 9.5 % | 7.2 % | 5.54 | 4.72 | -0.02 |
| Italian (Manzoni) | Latin | 10.3 % | 8.1 % | 5.36 | 4.79 | +0.27 |
| Italian (Manzoni) | **Italian** | **51.5 %** | 39.7 % | 5.46 | 4.77 | -0.04 |

**Reading.**

1. **The design is sound**: the Latin/Latin cell reproduces the published B|Latin result
   (93.2 % here vs 93.1 % published) with a different Latin text and a different Latin model.
   The Voynich B section, the segmentation and the solver are therefore correctly wired.
2. **The model dominates**: mismatched cells fall to ~10 %, whatever the plaintext. A wrong
   language is not readable even when the plaintext is the model's own language.
3. **The Italian matched cell reaches only 51.5 %**, far below the 80 % power criterion, even
   though model and plaintext are the same author and the same book. The multi-author model of
   the Codex study does no better (26.5 %). No Italian cell has power.
4. **It is not a model-size problem.** On held-out continuous text the two models have the
   same quality: cross-entropy 2.56 bits (Latin) and 2.56 bits (Italian), unigram entropy 3.94
   and 3.95. Adding authors or text cannot repair a deficit that is not there.

Seed spread is small (e.g. Italian/Italian train bits 4.77-4.81 over six seeds), so the 51.5 %
is not one lucky or unlucky annealing run.

**Pre-registered oracle check - negative, reported honestly.** I planned to score the true
key as an oracle. It fails structurally: the true key maps each 1-2 letter control word, so
within-word 5-letter windows are rare and repetitive. Measured: oracle 9.58-9.71 bits, random
keys 7.08-8.13, solver 3.30-5.46. The true key is *worse than random* under the objective the
solver optimises, and 156-171 of the 1,248-1,322 re-segmented symbols cover more than one
true letter across their occurrences. The oracle is therefore not a bound on what the solver can reach,
and the pre-registered classification ("search failure" / "model mismatch") cannot be applied
as intended. What the numbers do say: the solver's objective is not aligned with the true key,
so exact-word accuracy and bits/letter measure different things.

## R3 - Published power curve (Codex `PUISSANCE.json`, seuil 1)

| control | letters/symbol | exact words | order gain |
|---|---:|---:|---:|
| naibbe Pliny 10 blocks | 16.1 | 0.15 % | -0.03 |
| naibbe Columella 10 blocks | 16.7 | 1.13 % | -0.08 |
| naibbe Pliny 15 blocks | 21.6 | 0.90 % | 0.19 |
| naibbe Columella 15 blocks | 21.2 | 0.38 % | 0.14 |
| naibbe Pliny 25 blocks | 29.7 | 8.92 % | 0.21 |
| naibbe Columella 25 blocks | 32.4 | 15.12 % | 0.53 |
| naibbe Pliny 40 blocks | 44.1 | 18.29 % | 0.15 |

Even a true message of the tested family is read at <= 18 % at 16-44 letters/symbol; the
Voynich segmentation gives 14.5-18.6 letters/symbol. This is context, not proof: the matched
control is easier than a Naibbe ciphertext because its segmentation is tailored to the
section's own symbols (which is why B|Latin reaches 93 % at 16.6 letters/symbol).

## What this establishes, and what is missing

**Established.**

- The exact experiment Q53 asks for was already run by the Codex project with a six-author
  Italian model: the matched control is still not read, so there is no power and the Voynich
  cannot be tested in Italian.
- Independently, on ZL B, the Latin chain reproduces the published power result (93 %), while
  the Italian chain reaches at most 51.5 % even in the best-matched case (same author, same
  text genre for model and plaintext) - and the two models are of equal quality on held-out
  text (2.56 bits each).
- Therefore the Italian failure is not caused by a lack of authors or data. More authors
  cannot close Q53.

**Missing, and why no further progress is possible from text alone.**

- To close Q53 positively one would need a matched control read at >= 80 % in Italian. The
  bottleneck is the solver's search on the Italian side (its found key is far from the true
  key while the model is as good as the Latin one), not the corpus. Changing the solver
  (temperatures, penalty, segmentation) is a methodological change that must be validated on
  the matched control before any Voynich run; that is a new experiment, not more text.
- From text alone we do not know the true segmentation, the symbol-to-letter mapping, or
  whether the family even holds for the Voynich. The matched control is the only validation
  available, and it fails in Italian. No additional transcription, corpus or author can make
  the control readable.
- The "other languages" part of Q53 was not extended beyond Latin and Italian here; the same
  design would apply, but nothing suggests a different outcome without a solver change.

## Limitations

- Our two language models are single-author (Caesar, Manzoni), unlike the Codex six-author
  model; they are symmetric across languages, which is the point of the 2x2, but they are not
  the Codex models. The published numbers are quoted separately and never merged with ours.
- Only section B of ZL was run (the only section with demonstrated power in Latin), only one
  transcription, one segmentation, one solver setting, six seeds, threshold 20.
- The threshold 20 and the matched-control design are post-hoc choices of the original study;
  we inherit them. The exact-word metric counts words where every unmasked letter is right.
- The solver is stochastic; the reported cell value is the seed with the best training score,
  as in the original code.
- No claim is made about meaning, language or cipher of the Voynich text.

## Files

`PRE-REGISTRATION.md`, `REPORT.md`; `src/prepare.py` (input texts), `src/cells.py` (matched
control, solver driver, oracle); `data/codex/` (Codex study sources and JSON, unmodified);
`data/input_hashes.txt`; `data/lm_train_*.txt`, `data/plain_*.txt`, `data/{latin,italien}.bin`
(language models); `data/cell_*.json` (our four cells); `data/log_cell_*.txt`.
