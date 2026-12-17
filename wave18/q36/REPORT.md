# Q36 - The S127 hypothesis: can its constraints be stated and tested without the language?

Workstream Q36, wave 18, Voynich assault, 2026-12-17. Folder: `wave18/q36/`.
Pre-registration: `PRE-REGISTRATION.md` (written before any statistic of this workstream was computed).
Sources: Codex repo `docs/PISTES.md` ("Après l'étude 127") and `research/2026-12-15-ordre-des-mots/RAPPORT.md` + `DECISION.md` (S127); our waves `wave5/c7-ciphers` and `wave6/f0-matrix`. No word is assigned a meaning anywhere.

## Résumé (français)

**Question.** L'hypothèse de l'étude 127 - les mots gardent leur ordre, les lettres sont brouillées à l'intérieur de chaque mot, douze lettres ont deux graphies choisies au hasard - impose-t-elle des contraintes vérifiables sans connaître la langue, et peuvent-elles être énoncées et testées ?

**Méthode.** Quatre contraintes sont énoncées formellement : C1 le texte doit être typique de son propre mélange intra-mot ; C2a le canal du multiensemble de signes doit conserver la dépendance de la langue en clair ; C2b deux mots de même multiensemble sont le même mot ; C3 les graphies d'une même lettre sont échangeables. ZL, IT et GC sont comparés à des contrôles hébreu (Genèse), latin (César) et italien (Manzoni), plus un témoin construit exactement selon H.

**Résultats.** Le témoin exact de H passe tous les tests de calibration (C1 : p = 0,35/0,84/0,72 ; uniformité des anagrammes : X²/dl = 1,03). Le manuscrit échoue à C1 (ZL : z = -603 pour h2, +26 pour la position, +130 pour la dépendance de frontière ; IT et GC identiques) et à C2a : le gain de Markov du canal multiensemble vaut 0,038 bit (ZL), 0,025 (IT) contre 0,85 en hébreu, 0,44 en latin, 0,67 en italien. C2b n'est pas rejetée (z = 0,9). C3 n'est pas testable sans clé justifiée indépendamment.

**Conclusion.** Oui, les contraintes peuvent être énoncées ; les deux contraintes décisives sont testables et réfutent la famille pour toute langue naturelle connue. Ce qui manque est une clé externe (crib) : aucun test interne au texte ne peut plus départager les variantes restantes.

## Question

Q36 in the open-questions map: *"S127: the hypothesis imposes verifiable constraints even without knowing the language - can they be stated and tested?"* (row state: open; ours: partial - "cipher-family constraints compared; not the specific word-order key").

S127 studied a Hebrew reading of the Reddy word file in which the scribe uses 34 signs for 22 letters, twelve letters have two spellings chosen at random per occasion, and the letters are scrambled inside each word; words keep their order. Its solver built a key from order-free statistics on 20 faces and predicted the order of word pairs on 23 further faces. The key it proposed failed all three pre-registered predictions (novel letter combinations 62.94% vs >= 75%, direction 52.35% vs >= 55%, sequence-decided pairs 10.34% vs >= 12%), while its positive controls on seven Hebrew books recovered 235/238 correspondences and 23,147/23,571 occurrences. The report concludes that the hypothesis imposes verifiable constraints even without knowing the language. Q36 asks us to state them and test them.

## Hypothesis H

The calibrated S127 model, as I test it: the plaintext is a natural-language word sequence (22 letters) whose segmentation is the file's; the observed text is produced by (i) replacing each letter occurrence by one of its 1-2 signs, chosen at random independently per occasion, and (ii) applying a uniform random permutation of the letters inside each word. Every sign has one value.

Two remarks fix the scope. First, step (ii) makes the observed text a *within-word shuffle of the plaintext*; nothing else. Second, step (i) only refines the sign alphabet: the multiset of signs of a word is a refinement of its multiset of letters.

## The constraints, stated without knowing the language

- **C1 - within-word exchangeability.** Since observed = shuffle(plaintext) and shuffle(observed) has the same distribution as shuffle(plaintext), every statistic T that is not invariant under within-word permutation must have the observed text inside the bulk of its own within-word shuffle ensemble. Equivalently: no order information may exist beyond the bag channel.
- **C2a - the bag channel is the plaintext.** The sequence of within-word sign multisets is a refinement of the plaintext word sequence. Hence for any dependence measure T monotone under refinement, T(bag) >= T(plaintext). In particular the Markov gain G and the word mutual information I satisfy G(bag) >= G(plaintext), and since bag is a function of the surface, G(bag) <= G(surface).
- **C2b - anagram identity.** Two surface forms with the same multiset are the same plaintext word, hence context-interchangeable: their next-word distributions coincide.
- **C3 - homophone exchangeability.** The two signs of a letter are exchangeable given the underlying word, position and context.
- **C4 - word order and direction.** The bag sequence carries the plaintext order statistics including its direction asymmetry.
- **C5 - length and inventory.** Sign length = letter length + homophone extras; the sign inventory splits into at most 22 classes of size at most 2 with equal within-class distributions.

C1-C2b are testable from the text alone; C3 needs a key; C4's direction test needs a reference model; C5 is weakly constraining.

## Data

| corpus | source (read-only) | words | units/word |
|---|---|---:|---:|
| ZL | tokens_zl.jsonl (IVTFF ZL3b) | 38,623 | 4.48 |
| IT | tokens_it.jsonl (IVTFF IT2a) | 37,759 | 4.54 |
| GC | tokens_gc.jsonl (v101) | 10,936 | 2.90 |
| LATIN | Caesar, Gutenberg #218 | 20,547 | 6.00 |
| ITALIAN | Manzoni, Gutenberg #45334 | 167,239 | 4.29 |
| HEBREW | Genesis, Sefaria (niqqud stripped, final forms merged) | 20,717 | 3.78 |

EVA glyph units are the C7 greedy split (cth ckh cph cfh ch sh, else character); Latin/Italian/Hebrew units are characters. GC is used for C1 only (its alphabet is not EVA-comparable). Full definitions and thresholds: `PRE-REGISTRATION.md`.

## Results

### C1 - within-word exchangeability (T1)

200 within-word shuffles per corpus (seed 20261217), two-sided Monte Carlo p. C1 is rejected when at least two of the three statistics have p <= 0.01.

| corpus | h2 obs / ensemble | z | F7b obs / ensemble | z | F4 obs / ensemble | z | C1 |
|---|---|---|---|---|---|---|---|
| ZL | 2.249 / 3.562 | **-603** | 0.0248 / 0.0116 | **+25.9** | 0.2049 / 0.0349 | **+130** | rejected |
| IT | 2.260 / 3.564 | **-624** | 0.0265 / 0.0124 | **+26.4** | 0.1888 / 0.0322 | **+113** | rejected |
| GC | 2.256 / 2.982 | **-115** | 0.0308 / 0.0182 | **+8.6** | 0.1296 / 0.0605 | **+20.9** | rejected |
| LATIN | 3.138 / 3.927 | -504 | 0.0026 / 0.0014 | +6.2 | 0.0530 / 0.0201 | +25.5 | rejected |
| ITALIAN | 2.927 / 3.868 | -960 | 0.0005 / 0.0004 | +3.7 | 0.0592 / 0.0142 | +88.4 | rejected |
| HEBREW | 3.628 / 3.895 | -115 | 0.0170 / 0.0104 | +10.4 | 0.0872 / 0.0218 | +46.9 | rejected |

**Calibration control.** One extra shuffle per corpus - exactly an output of H - must NOT be rejected. Its p-values are ZL 0.35/0.84/0.72, IT 0.08/0.39/0.92, GC 0.10/0.85/0.60, LATIN 0.75/0.01/0.26, ITALIAN 0.69/0.91/0.87, HEBREW 0.20/0.32/0.51. No control is rejected (the Latin 0.01 is one statistic out of three, at the nominal rate for a single draw). The test is therefore exact for H's output and does not reject by construction.

Language controls are also rejected - as they must be, since they have real order structure. What matters is that H's output *cannot* be: H is rejected for ZL, IT and GC on all three statistics, with F4 and F7b z-scores larger than those of every natural-language control.

### C2a - the bag channel must carry the plaintext (T2)

Markov gain G (b8 5-fold cross-validated pipeline, reproduced: ZL surface G = 0.0455 +/- 0.0021 against b8's published 0.046). Full corpora:

| corpus | G surface | G bag | G(surface) - G(bag) |
|---|---:|---:|---:|
| ZL | 0.0455 +/- 0.0021 | **0.0378 +/- 0.0018** | 0.0077 |
| IT | 0.0323 +/- 0.0012 | **0.0251 +/- 0.0016** | 0.0073 |
| LATIN | 0.4427 +/- 0.0099 | 0.4405 +/- 0.0088 | 0.0022 |
| ITALIAN | 0.7011 +/- 0.0053 | 0.6674 +/- 0.0048 | 0.0337 |
| HEBREW | 0.8466 +/- 0.0220 | 0.7504 +/- 0.0200 | 0.0963 |

Size-matched check (first 15,000 words): ZL 0.0143 / 0.0018, IT 0.0000 / 0.0000, LATIN 0.3777 / 0.3783, HEBREW 0.8428 / 0.7503.

Under H, `G(bag)` *is* the plaintext's G: the bag is invariant to the shuffle by construction, so H's output from Hebrew has G(bag) = 0.75, from Latin 0.44, from Italian 0.67. The Voynich's bag channel has 0.038 (ZL) and 0.025 (IT), i.e. 12 to 20 times below the smallest language control (and 200-400 times at matched size). The pre-registered rule (reject if below half of the smallest control and that control >= 0.15) rejects C2a with a wide margin. The DPI ordering G(bag) <= G(surface) holds in every corpus, as a consistency check.

The pre-registered secondary raw-MI check is reported as inconclusive, not as support: plug-in word MI is dominated by vocabulary-size bias (ZL surface 5.65 / bag 5.15 bits vs Hebrew 7.02 / 6.35), so it cannot discriminate; G is the proper-scored primary.

### C2b - anagram identity (T3)

Bags with >= 60 tokens and >= 2 forms; pooled plug-in I(form; next word), 199 within-class permutations. In ZL, 47.9% of tokens are in multi-form bags (6,244 bags vs 8,002 distinct forms; the top form holds 83% of tokens in multi-form classes).

| corpus | classes / tokens | I observed | null mean +/- sd | z | C2b |
|---|---:|---:|---:|---:|---|
| ZL | 45 / 7,382 | 11.449 | 11.211 +/- 0.271 | 0.9 | not rejected |
| IT | 45 / 7,602 | 11.191 | 10.916 +/- 0.256 | 1.1 | not rejected |
| LATIN | 2 / 250 | 0.657 | 0.581 +/- 0.058 | 1.3 | not rejected (2 classes: no power) |
| HEBREW | 23 / 3,304 | 10.265 | 6.843 +/- 0.212 | **16.2** | rejected |

The constraint **survives** in ZL and IT: form within a bag does not predict the next word beyond chance. The Hebrew control shows the test can detect the effect; Latin is underpowered. I report this honestly: C2b does not discriminate H from a language in ZL because 83% of multi-form tokens belong to a single dominant form.

### C3 - uniform-permutation part of the shuffle mechanism

Conditional on the bag, every position is uniform over the multiset. Aggregate X^2 on the first sign of each word over bags with >= 30 tokens (E[X^2] = df under H):

| corpus | X^2/df first | X^2/df last | df first |
|---|---:|---:|---:|
| ZL | **74.2** | **79.6** | 642 |
| IT | **74.8** | **80.0** | 627 |
| LATIN | 46.6 | 42.2 | 250 |
| HEBREW | 49.1 | 44.6 | 233 |
| exact H output (ZL shuffled) | **1.03** | 0.98 | 642 |

The exact H output is calibrated at 1.0; the manuscript is at 74. This rejects the *uniform* shuffle, with strong positional grammar (e.g. bag {l|o}: `ol` 560 vs `lo` 20; {d|e|sh|y}: `shedy` 434 vs `dshey` 11). Natural languages are also far from uniform (47-49), so this test alone separates H from the data, not the data from a language.

### C4, C5 and C3 (homophones) - what cannot be tested

- **C3 (homophone exchangeability).** Without an independently justified key there is nothing to condition on: any pairing of signs can be chosen after the fact. S127's key search is the only operational version, and its key failed all three held-out predictions. A necessary condition *if* a key is proposed: swapping the two signs of a letter must leave the likelihood unchanged and the paired signs must have identical positional and contextual profiles. No such key exists in the public record, so this stays open.
- **C4 (direction).** H destroys all within-word order and the bag sequence is direction-free, so the reading direction is structurally unidentifiable from the text alone; S127's second program needed the reference lexicon to test it. Order itself is already covered by C2a.
- **C5.** The inventory count is compatible (31 signs can be split into <= 22 classes of size <= 2), and the mean lengths are compatible (Hebrew 3.78 letters + expected homophone extras vs ZL 4.48 units). This channel is too weak to test anything else without a key.

## Verdict on Q36

**Yes, the constraints can be stated, and the decisive one can be tested without knowing the language - and it refutes the hypothesis family.**

- C1 is rejected for ZL, IT and GC (three of three statistics each), while the exact H output passes calibration.
- C2a is rejected: H requires the bag channel to have the plaintext's dependence (>= 0.44 bits for every language tested, 0.75 for bagged Hebrew itself); the manuscript's bag has 0.038 (ZL) and 0.025 (IT), and even its *surface* is only 0.046. The closest attested language is 12 times above. This argument uses neither the key, nor the uniform-shuffle assumption, nor the number of homophones: it holds for every variant of "within-word rearrangement with 1-2 spellings per letter on the file's words".
- C2b survives (ZL z = 0.9) but has little power; C3 and C4 cannot be tested from text alone without external data.
- The uniform-shuffle mechanism is additionally rejected by the position-uniformity test (74 vs calibration 1.03).

## What is missing, and why no further progress from text alone

To revive the family one would need **a plaintext language whose word-order dependence is <= 0.04 bits** - none is attested, and the three tested are 10-20x above - or a **rejection of the premise that the file's words are the plaintext's words**, which is outside S127's model. To settle the homophone and direction constraints one would need an **externally justified key** (a crib, a bilingual, or an independent homophone assignment) and a **reference language model**; any key chosen from this text and tested on this text is circular, which is exactly what S127's held-out design and its failed predictions illustrate. What we established instead: the bag channel of the manuscript is not language-like at all, so no reading of the S127 type can be salvaged from the text alone.

Relation to our earlier work: C7 showed that no classical cipher or generator family reproduces the anomaly profile, and F0 left all families strained but none refuted. Q36 adds a refutation that is specific: any word-preserving within-word rearrangement with homophones is incompatible with a natural-language plaintext.

## Limitations

- G is a cross-validated estimate; its absolute scale depends on corpus size and vocabulary (the 15k size-matched check gives the same verdict).
- The Hebrew control is biblical Genesis (20.7k words), not the post-biblical prose of S127's editions; the bag-channel bound only needs a lower bound on language G, and Genesis is the *lowest* of the three controls.
- RAW MI is reported but uninformative (vocabulary bias).
- The C2b test has low power in ZL; its non-rejection is not evidence for H.
- GC is excluded from G because its alphabet is not EVA-comparable.
- No access to the originals; the Reddy file was used only through S127's published description.

## Reproduction

    cd wave18/q36/src
    python3 prep_hebrew.py        # data/hebrew_genesis_lines.txt
    python3 t1_shuffle.py         # data/t1_results.json   (~2 min)
    python3 t2_bag.py             # data/t2_results.json
    python3 t2_bag.py ZL IT LATIN HEBREW --n 15000   # size-matched check
    python3 t3_anagram.py         # data/t3_results.json, data/t3_top_classes.csv

Files: PRE-REGISTRATION.md, REPORT.md; src/q36lib.py (corpora, metrics, G pipeline adapted from wave5/b8-neighbors and wave5/c7-ciphers), src/prep_hebrew.py, src/t1_shuffle.py, src/t2_bag.py, src/t3_anagram.py; data/hebrew_genesis_lines.txt, data/gen_*.json (Sefaria source), data/t1_results.json, data/t2_results.json, data/t3_results.json, data/t3_top_classes.csv.
