# Q54 - Other word cuts: can a more powerful design test whole-word and three-piece segmentation?

Workstream Q54, wave 15, 2026-12-16. Folder: `wave15/q54/`.
Project: Voynich assault (Beinecke MS 408). **No decipherment is claimed.**
Pre-registration: `PRE-REGISTRATION.md`, written before any HMM marginal likelihood was computed.

## Résumé (français)

**Question.** Dans l'étude du 13 décembre du projet `alxbouchard/voynich-research`, les découpages « mot entier » et « trois morceaux » n'ont pas atteint la puissance nécessaire ; un dispositif plus puissant peut-il les tester ?
**Source.** `docs/PISTES.md` (pistes des 8-9 décembre) et `research/2026-12-13-autres-decoupages/` (RAPPORT.md, PROTOCOLE.md, RESULTATS.json, decoupages.py), via la carte `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (Q54).
**Données.** `ZL3b-n.txt` et `IT2a-n.txt` (transcriptions partagées) ; César, *Guerre des Gaules* I-VIII (modèle de langue latin) ; Pline l'Ancien XVI et Augustin (texte clair des témoins, absents du modèle).
**Méthode.** (1) Audit reproduisant les découpages du Codex sur ZL. (2) Dispositif pré-enregistré de marginalisation exacte : HMM à 22 lettres, transitions bigrammes latines, émissions de Dirichlet par morceau, EM de Baum-Welch, gain de vraisemblance hors échantillon. (3) Solveur de recuit du Codex réutilisé avec un modèle latin local : témoin apparié puis Voynich, ZL et IT, avec mélanges.
**Résultats.** L'audit reproduit le chiffre du Codex (439 jetons en trois morceaux, 1,91 % du B) et montre que le découpage en trois ne diffère de celui en deux que sur 2,43 % des jetons. Le HMM échoue à son contrôle positif : sur les signes composés, où le solveur du Codex lit 99,8 %, la solution douce n'atteint que 10,7 % de lettres exactes, et le VRAI découpage a une vraisemblance hors échantillon inférieure (-2,48 bits/morceau) à une solution relâchée (-2,06) : la sélection par vraisemblance rejetterait la famille même quand elle est vraie. Sur le mot entier le vrai découpage est préféré (-2,53 contre -2,77) mais l'EM reste bloqué à 10,7 %. Le solveur, sur trois morceaux, lit le témoin à 69,1 % (Codex : 70,3 %) ; le Voynich donne 5,667 bits (ZL) et 5,714 (IT) contre 5,315 au témoin : le critère des bits échoue de 0,05 (ZL) et 0,10 (IT), et le gain d'ordre (0,20-0,27 ZL ; 0,18 IT) reste à la limite de la moitié du gain du témoin (0,189).
**Limites.** Un seul modèle latin local (César), un seul texte-clair de témoin, seuil de 20 occurrences, un mélange par condition, HMM optimisé par EM seulement.
**Prochain test.** Pour le mot entier, aucun test purement textuel n'a de puissance démontrée : il faudrait un criblage externe ou un corpus beaucoup plus long. Pour les trois morceaux, refaire le témoin avec le modèle multi-auteurs du projet Codex jusqu'à dépasser 80 %, puis rejouer le critère continu sur ZL et IT.

## 1. Question

Q54 of the Codex open-questions map: *"Other word cuts: whole-word and three-piece segmentation remain without power; can a more powerful design test them?"* (repo state `open`, our status `not addressed` before this wave). The question is about the message-or-generator test of the Codex project: given a cut of the words into units that would each stand for a letter, can the Voynich be shown to be, or not to be, a message in that family?

## 2. Source

- `docs/PISTES.md`, "Pistes des 8 et 9 décembre": *"Autres découpages : fait le 13 décembre. Les signes composés sont écartés avec un test puissant ; le mot entier et les trois morceaux restent sans puissance."*
- `research/2026-12-13-autres-decoupages/`: RAPPORT.md (results), PROTOCOLE.md (pre-registered design), decoupages.py (the three cuts and the paired witness), RESULTATS.json / BILAN.json (raw numbers), lancer.py (driver).
- The chain it extends: `research/2026-12-08-message-ou-generateur/` (solver `solveur.cpp`, `essai.py`, `commun.py`, `modele_langue.py`).

Related waves of this project: `wave2/c2-solver` (our own unsupervised solver failed its Naibbe calibration, 3.5 % token accuracy against 60 % required, which is why design B reuses the Codex solver rather than ours); `wave10/p-hmm-gain` (at the word level our HMM-gain estimator failed its known-answer controls, consistent with design A here); `wave7/g2-suffix-grammar` (the Voynich suffix-class transition matrix is indistinguishable from Latin/Italian prose, so word-level order alone is not evidence against a message: what Q54 asks is key recoverability, not order).

## 3. Data

| input | origin | role |
|---|---|---|
| ZL3b-n.txt | shared read-only transcription (`tmp/voynich-2026-12-16/`) | Voynich EVA-, sections A and B |
| IT2a-n.txt | shared read-only transcription | Voynich EVA-T, replication |
| latin_pg218.txt | Caesar, *De Bello Gallico* I-IV (Gutenberg #218) | letter LM (order 5) |
| caesar_gallic_wars_V-VIII_latin.txt | Caesar V-VIII (wave 4) | letter LM |
| nathist_book16.txt | Pliny, *Natural History* XVI | paired-witness plaintext |
| augustine_confessiones_latin.txt | Augustine (wave 4) | paired-witness plaintext |

No image or physical measurement is needed for this question; it is a text-statistical question.

## 4. Method

### 4.1 Cut audit (reproduction)

The Codex reader (`commun.lire_ivtff`) and the Codex segmentation functions (`decoupages.seg_mot`, `seg_deux`, `seg_trois`, `seg_signes`) are copied verbatim into `src/`. Pages are the blocks and every fifth page is held out, exactly as in the Codex drivers. For each cut we count the piece types kept at the 20-occurrence threshold, their token coverage, and the number of order-5 windows of consecutive kept pieces in the held-out blocks (the windows the order-5 solver can score). We also compare the three-piece and two-piece analyses token by token. Code: `src/cuts_audit.py`, output `data/cuts_audit.json`.

### 4.2 Design A (pre-registered): exact marginalisation

Family: there is a map from piece types to 22 letters such that the piece sequence is a homophonic encoding of a Latin letter sequence. H1 is a 22-state HMM with Latin letter-bigram transitions (Caesar, add-0.5) and Dirichlet-multinomial emissions per piece type (alpha = 0.1); H0 is a one-state unigram. MAP-EM (Baum-Welch), 5 restarts, 30 iterations; score = held-out log marginal likelihood per piece, restricted to test pieces seen in training. Positive control of the implementation: the composed-signs cut, where the Codex solver reads the witness at 99.8 %. Pre-registered power gate: witness gain >= 0.10 bits/piece **and** witness letter accuracy >= 0.50; if the gate fails, the cut is declared powerless and the Voynich is not scored. Code: `src/hmm_homophone.py`, `src/diag_em.py`, `src/diag_em2.py`.

### 4.3 Design B: hard-key annealing solver

The Codex solver (`solveur.cpp`, compiled unchanged), driver (`essai.py`) and cuts (`decoupages.py`) are reused unchanged except for paths. Letter LM: order 5, 22 letters, absolute discounting, built with `modele_langue.py` from Caesar I-VIII (333,083 letters), which does not overlap the witness plaintext (Pliny 16 + Augustine). Paired witness: the Codex construction verbatim (same inventory and frequencies as ZL section B, plaintext mapped to letters by Latin unigram), always built on the ZL inventory as in the Codex driver. Runs: 6 seeds x 1000 sweeps, threshold 20. Decision rule of the Codex protocol: a combination is *compatible* only if the Voynich order gain reaches half the witness gain **and** its held-out bits do not exceed the witness bits by more than 0.3; otherwise the family is rejected for that section, language and cut.

## 5. Results

### 5.1 Cut audit

| section | cut | kept pieces | coverage | order-5 windows (held out) | windows / kept |
|---|---|---:|---:|---:|---:|
| B | whole word | 168 | 0.574 | 349 | 2.08 |
| B | two pieces | 292 | 0.825 | 2083 | 7.13 |
| B | three pieces | 291 | 0.825 | 2100 | 7.22 |
| A | whole word | 70 | 0.408 | 20 | 0.29 |
| A | two pieces | 145 | 0.780 | 1005 | 6.93 |
| A | three pieces | 147 | 0.783 | 1055 | 7.18 |

Three-piece vs two-piece on B: 560 of 23,039 tokens differ (2.43 %); 439 tokens (1.91 %) are analysed in three pieces, matching the Codex report ("439 mots sur 23 039"). The three-piece cut is therefore not a distinct hypothesis for 97.6 % of the text; and the whole-word cut leaves 3.4 times fewer order-5 windows per kept piece than the cut that had power.

### 5.2 Design A: marginal-likelihood HMM

The gate was evaluated on the positive control (composed signs). The witness gain was 0.94 bits/piece (>= 0.10) but the posterior letter accuracy was 0.087 (gate: >= 0.50): **the gate fails and the HMM is powerless by its own pre-registration**. The Voynich was therefore not scored; a first smoke run had produced numbers before the gate, and they are not reported or interpreted.

Diagnostics of why it fails:

| witness | held-out ll, TRUE key | held-out ll, best soft EM solution | soft-solution letter accuracy |
|---|---:|---:|---:|
| composed signs | -2.476 | -2.061 | 0.107 |
| whole word | -2.531 | -2.773 | 0.107 |

On the composed-signs witness the true key is *worse* than a relaxed solution, so a likelihood-based design would reject the family even when it is true. On the whole-word witness the true key is preferred, but EM cannot reach it (10.7 % letters exact against a 100 % true key). The design is either invalid or under-optimised; it is not a more powerful test.

### 5.3 Design B: solver

Witness calibration with the local LM (own runs, 6 seeds x 1000 sweeps unless stated):

| witness cut | scored under | exact words among read | held-out bits | Codex (their LM) |
|---|---|---:|---:|---|
| composed signs | signs | (not rerun) | - | 99.8 %, 2.72 bits |
| two pieces | two pieces | 0.922 (1 seed x 50) | 4.283 | 93.1 %, 3.45 bits |
| three pieces | three pieces | 0.691 | 5.315 | 70.3 %, 4.87 bits |
| whole word | whole word | 0.014 | 7.030 | 31.4 %, 7.35 bits |
| whole word | two pieces | 0.201 | 5.690 | - |

The local LM reproduces the two-piece calibration (92.2 % vs 93.1 %), so it is of comparable quality. Three-piece Voynich runs (witness: 5.315 bits, gain 0.377):

| text | real bits | shuffled bits | gain | bits criterion (<= 5.615) | gain criterion (>= 0.189) |
|---|---:|---:|---:|---|---|
| ZL, shuffle 1 | 5.667 | 5.864 | 0.197 | fail (by 0.053) | pass |
| ZL, shuffle 2 | 5.667 | 5.935 | 0.268 | fail (by 0.053) | pass |
| IT, shuffle 1 | 5.714 | 5.891 | 0.178 | fail (by 0.099) | fail (by 0.011) |

Under the Codex both-conditions rule the three-piece family is **rejected** in both transcriptions, but the margin is small and, because the witness is not powered (69.1 % < 80 %), the Codex protocol itself would not authorise the test: these numbers are descriptive.

### 5.4 What nesting gives and does not give

- Whole word is a sub-family of one-or-two pieces: a word-level message is a two-piece message where both pieces of a word carry the same letter. But the two-piece solver has no power on a whole-word witness (20.1 % exact), so the powered two-piece rejection does **not** transfer. 
- Three pieces is 97.6 % the same text as two pieces, whose family was rejected with a powered witness (93.1 %). The remaining 2.4 % is the only part that is a distinct hypothesis, and the direct three-piece run above is marginal on it.

## 6. Can Q54 be closed?

**Whole word: no, not with this text.** Every design tried fails for a structural reason, not for lack of effort: a whole-word message has exactly one plaintext letter per word, so the key has one entry per word type (168 kept in B, 3243 in total) but the LM sees only 349 order-5 windows. The best hard-key search recovers 55 % of the kept symbols (31 % exact in Codex, 1.4 % with our LM); EM on the exact marginalisation reaches 10.7 %; a whole-word witness under the two-piece pipeline reaches 20.1 %. No text-only design we could construct creates the missing constraints. Closing it would need external information: a crib (a passage whose content is known otherwise), a second copy, or much more text of the same kind.

**Three pieces: in substance yes.** The cut is 97.6 % identical to the two-piece cut, which was rejected with a powered witness. The direct three-piece run, though not authorised, rejects on the bits criterion in ZL and IT and sits at the gain boundary. The remaining uncertainty is the witness power (69 %), not the Voynich.

## 7. Limitations

- One local Latin LM (Caesar I-VIII), one witness plaintext (Pliny 16 + Augustine); the Codex multi-author LM is not available here.
- The Codex witness was not powered, so all three-piece Voynich numbers are descriptive under the project's own rule.
- One shuffle per condition for the gain (two for ZL); the gain moves between 0.20 and 0.27 for ZL.
- Threshold 20 occurrences, as in the source study; other thresholds were not run.
- The HMM uses one LM, one prior (alpha = 0.1) and EM only.
- The forced three-piece variant (every word of length >= 3 split in three) was tried exploratorily: 66,393 pieces, witness exact-read 0.6 % at 1 seed x 50 sweeps. It is not a more powerful design and is not used for any conclusion.

## 8. Next test

Pre-registered for a future wave with the Codex multi-author LM: rebuild the three-piece witness until it passes the 80 % gate, then apply the both-conditions rule to ZL and IT. For the whole-word cut, no text-only test is pre-registered, because the audit shows it cannot reach the gate; a crib-based test would be the next admissible design.

## 9. Reproduction

All code, data and outputs are in this folder.

```sh
cd wave15/q54
python3 src/cuts_audit.py                          # 5.1 -> data/cuts_audit.json
python3 src/hmm_homophone.py signes --restarts 2 --iters 10   # 5.2 smoke
python3 src/diag_em.py                              # 5.2, composed signs
python3 src/diag_em2.py mot 0.1 30                  # 5.2, whole word
# Design B needs data/solverWork: solveur.cpp compiled, latin.bin from latin_lm_source.txt
python3 src/run_cut_solver.py trois --force         # 5.3, ZL real
python3 src/run_cut_solver.py trois --force --shuffle 1
python3 src/run_cut_solver.py trois --force --shuffle 2
python3 src/run_cut_solver.py trois --force --transcription IT
python3 src/run_cut_solver.py trois --force --transcription IT --shuffle 1
python3 src/run_cut_solver.py mot                   # whole-word witness
python3 src/run_cut_solver.py deux --witness-cut mot --force   # 5.4
```

Files: `src/` (Codex code verbatim: commun.py, decoupages.py, essai.py, modele_langue.py; our code: cuts_audit.py, hmm_homophone.py, diag_em.py, diag_em2.py, mycuts.py, run_cut_solver.py) and `data/` (cuts_audit.json, solver_*.json, hmm_*.json, solverWork/).
