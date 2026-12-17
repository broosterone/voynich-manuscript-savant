# Q11 - Inscriptions of f75v / f76r and the text

**Verdict: NEGATIVE (bounded).** None of the pre-registered linkage tests is
supported in either transcription. The odd structures are real transcription
facts, but they do not behave as pointers, abbreviations or acrostics of the
surrounding text.

## Abstract (French)

**Question.** Les dix inscriptions doubles de 75v et les neuf signes isoles de
76r peuvent-ils etre relies a une partie du texte ? **Source.** Codex repo,
`docs/PISTES.md` apres l'etude 152 (`research/2026-12-15-entre-les-lignes`) ;
Q11 de la carte des questions ouvertes. **Donnees.** ZL3b-n.txt (EVA) et
IT2a-n.txt (EVA-T), f75v et f76r. **Methode.** Pre-enregistrement ecrit avant tout
calcul de liaison ; tests lexicaux apparies a des temoins (etiquettes etrangeres
de la meme section, permutations de glyphes, chaine de Markov de la page).
**Resultats.** Aucun test n'atteint son seuil : K = 1/9 pour les initiales des
mots suivants (seuil 5, p = 0,70) ; sous-chaine acrostiche 4 (ZL) / 3 (IT)
(seuil 6) ; moyenne d'appariement des 20 etiquettes 3,30 / 3,45 contre 4,22 /
3,93 pour les etiquettes etrangeres (p >= 0,9998) ; 0 etiquette reliee sur 20 ;
2 recurrences exactes (`qokal`, `dal`) contre 5,06 attendues. **Limites.**
Petit effectif, texte seul, ZL et IT partagent leur histoire editoriale.
**Prochain test.** Relier les etiquettes aux figures par leurs positions sur
les images IIIF de Yale, pas par le vocabulaire.

## Question and source

Q11 of the Codex repo map (wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md):

> S152: ten double inscriptions and nine isolated signs in 75v/76r suggest a control
> of another nature; can each inscription be linked to a part of the text?

The trail is `docs/PISTES.md` ("Apres l'etude 152") -> `research/2026-12-15-entre-les-lignes/`
(RAPPORT, METHODS, PROTOCOLE, sites152.py). Study 152 aligned tall letters with the
blanks of the adjacent line and failed its sensitivity gate. The two structures are
named in the ZL comments on the pages themselves:

- f75v: "Text near nymphs treated as two-word labels. That means 20 labels" -
  ten two-part labels, loci .18-.37 (`@Ln` + `+Ln`).
- f76r: "has 'key-like' sequence, here transcribed as L0 labels; at approximately
  the right place reading: sdqsolkrs" - nine single-glyph loci .4 .7 .10 .14 .18
  .22 .27 .31 .37.

## Data

| File | Content | Use |
|---|---|---|
| `tmp/voynich-2026-12-16/ZL3b-n.txt` | EVA, Zandbergen v3b (2025-05-13) | primary |
| `tmp/voynich-2026-12-16/IT2a-n.txt` | EVA-T, Takahashi 2a (2023, mod. 2025-06-25) | replication |
| `data/PISTES.md`, `data/entre-les-lignes_RAPPORT.md`, `data/METHODS.md`, `data/PROTOCOLE.md`, `data/sites152.py` ... | Codex repo sources | context only |
| `data/repo-tree.json` | Codex repo file list | provenance |

GC2a (v101) is not used: its alphabet is not EVA-comparable at glyph level. No
image, no semantic information, and no phonetic value is assigned to any sign.

## Method (short)

The full design, thresholds and multiplicity rules were written in
`PRE-REGISTRATION.md` **before** any observed linkage statistic was computed.

- Parser: `src/parse_ivtff.py` (strict IVTFF; `[x:y]` keeps the first reading).
- Text T = prose words of the page (323 at f75v in ZL, 321 in IT; 560 at f76r in
  ZL, 547 in IT).
- S(w) = length of the longest common substring of w with any word of T.
- **A1 (primary):** each isolated sign against the initial of the first word of
  the next text locus; Poisson-binomial null from the page's initial frequencies;
  success if K >= 5 in both transcriptions.
- **A2:** contiguous acrostic, LCSubstr of `sdqsolkrs` with the f76r initial
  string; null = 20,000 permutations of the sign multiset; success if >= 6.
- **B1 (primary):** mean S over the 20 labels vs 10,000 length-matched foreign-label
  sets drawn from the Ln words of other quire-M pages (f77r, f77v, f80r, f82r,
  f82v, f83v, f84r); p <= 0.01.
- **B2:** per-label Markov null (first-order chain trained on T, first glyph fixed,
  same length, 2,000 draws); linked if S >= 4 and p <= 0.0025 (Bonferroni); success
  if >= 2 linked and the same labels linked in both transcriptions.
- **B3:** exact whole-word recurrence vs the same foreign sets.
- **B4:** local contrast, S against lines .17/.38 minus S against lines .1-.12 and
  .43-.49, vs the same foreign sets.

## Results

All numbers are in `data/results.json`, `data/test_summary.csv` and
`data/per_inscription.csv`. Seeds are fixed (20261216).

| Test | ZL | IT | Threshold | Verdict |
|---|---|---|---|---|
| A1 sign = initial of next word | K = 1/9, p = 0.699 | K = 1/9, p = 0.710 | K >= 5 | negative |
| A2 acrostic LCSubstr | 4, p = 0.398 | 3, p = 0.980 | >= 6 | negative |
| B1 mean label match S | 3.300 (null 4.224), p = 1.000 | 3.450 (null 3.931), p = 0.9998 | p <= 0.01 | negative |
| B2 linked labels | 0/20 | 0/20 | >= 2 | negative |
| B3 exact recurrence | 2 (null 5.06), p = 0.981 | 2 (null 4.89), p = 0.976 | p <= 0.01 | negative |
| B4 local minus distant | -0.450 (null -0.503), p = 0.455 | -0.450 (null -0.742), p = 0.042 | p <= 0.01 | negative |
| A3 (descriptive) sign = initial of previous word | K = 2/9 | K = 2/9 | - | not significant |

Reading of the numbers:

- **A1.** The only match, in both transcriptions, is the sign `q` before the
  word `qotedshedy`: `q` is the most frequent initial of the page (113/560 =
  0.20), so one match is exactly what chance gives (expected 1.10). The nine
  signs are `sdqsolkrs`; the following words start `q q q c d s s c o` (ZL).
- **A2.** The best contiguous acrostic is 4 signs in ZL and 3 in IT; random
  permutations of the same sign multiset already reach 4 with probability 0.40.
- **B1/B2.** No label reaches the per-inscription linkage criterion. The highest
  S values are `qokal` and `qoted` (S = 5), both with Markov p > 0.37; in IT
  `olkchy` reaches S = 6 but p = 0.09. The 20 labels match the f75v text *less*
  than length-matched foreign labels do (3.30 vs 4.22 in ZL).
- **B3.** Only `qokal` and `dal` recur as whole words, fewer than the foreign
  control (null mean 5.06 in ZL). Both are among the most common words of the
  section, so their recurrence carries no specific link to this page.
- **B4.** There is no preference for the lines adjacent to the label block; the
  descriptive contrast is slightly negative in both transcriptions.

## Controls

- Foreign-label null (same section, same hand, length matched) for B1/B3/B4.
- Glyph-multiset permutations (A2) and first-order Markov words of the page
  (B2) preserve the length and glyph composition of each inscription.
- Initial-frequency Poisson-binomial null for A1 uses the page's own inventory.
- ZL and IT are analysed independently with their own alphabets and nulls; both
  give the same negative direction. They share editorial history, so this
  replication is weaker than an independent witness.

## Limitations

- **Power.** With 9 signs and 20 labels only a strong, systematic linkage could
  pass the thresholds. A negative bounds the effect; it does not prove that no
  form of linkage exists.
- **Text only.** The physical placement is only approximate in transcription;
  the ZL note itself says the key-like signs are at "approximately the right
  place". A sign written at a line boundary could belong to the previous line.
- **Editorial decisions.** The segmentation "two-word labels" and the L0
  treatment of the f76r signs are transcriber choices, not manuscript facts.
- **Null choice.** The Markov and foreign-label nulls are two reasonable choices;
  another word model could shift individual p-values, though not the overall
  picture (no statistic is near a threshold).
- The f75v labels sit near nymphs, and the text-only design cannot use the
  drawings; the semantic linkage the question really asks about is out of reach
without image positions.

## Next test

1. Use the Yale IIIF images and the glyph-map coordinates to locate each label
   and each isolated sign physically, then test whether a label is nearer to a
   nymph or to a line of text than expected by layout alone.
2. Repeat the label-vs-text matching on all quire-M label pages with a larger
   foreign pool, to give B1 real power.
3. For f76r, test the nine signs against line-level properties (line length,
   number of words, first/last word length) rather than word initials.

## Files

- `PRE-REGISTRATION.md` - design fixed before results.
- `src/parse_ivtff.py` - strict IVTFF reader.
- `src/descriptives.py` - counts used only to define nulls.
- `src/null_setup.py`, `src/null_setup2.py` - null distributions.
- `src/q11_analysis.py` - the pre-registered tests.
- `data/results.json`, `data/test_summary.csv`, `data/per_inscription.csv` - outputs.
- `data/` - Codex repo sources fetched for context.

No deviation from `PRE-REGISTRATION.md` was made.
