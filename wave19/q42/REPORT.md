# Q42 - The exact 2016 Hebrew entry and anagram-free prediction - REPORT

Workstream Q42, wave 19, Voynich assault, 2026-12-17.
Folder: **wave19/q42/**. Pre-registration: **PRE-REGISTRATION.md**
(sha256 `729886eca6669b7e6bcd2ddc1941313ffc402e3d40a5871c7bf5d72d4f62c900`),
written before the line-2..28 statistics, the lexical counts and the
language-model scores were computed. No word is assigned a meaning anywhere.

## Abstract (French)

L'entree de 2016 est identifiee : Hauer et Kondrak, TACL 4, p. 84, section 5.4,
impriment les dix mots hebreux dans un ordre exactement inverse de la citation
de 2018, avec un het a la place du tav (signe 2). L'ecart d'ordre est un fait
de mise en page; l'ecart de lettre est unique et la forme tav est attestee
21 fois dans le WLC contre 0 pour la forme het, avec un avantage de 3,6 unites
log10 pour un modele de trigrammes: il s'agit d'une correction d'une lettre,
non d'une autre lecture. La prediction sans anagramme echoue: sur f1r.2-28,
7 groupes sur 45 donnent un mot hebreu exact, autant qu'une permutation
aleatoire des valeurs (p = 0,50); meme la couverture par anagramme (26/45,
p = 0,29) est au hasard, et la ligne publiee elle-meme n'est exacte que pour
2 a 3 des 10 mots (8 exigent un choix d'anagramme). Rien dans le texte seul ne
permet d'aller plus loin.

## Question

Codex register Q42 (**docs/PISTES.md**, "Apres l'etude 118"):

> Deux mots de la ligne hebraique suffisent a tester l'equivalence litterale.
> Il faudrait retrouver l'entree exacte de 2016 pour attribuer l'ecart, puis
> predire un passage sans choisir ses anagrammes. La correction d'une lettre
> n'apporte pas cette preuve.

Source study: alxbouchard/voynich-research, `research/2026-12-14-cle-hebraique/`
(RAPPORT.md, PROTOCOLE.md, CONSTAT.md, METHODS.md, FINALES.md, keys.csv,
summary CSV files). Prior wave work in this project: wave1/e2-lit surveyed
2024-2026 literature and did not reach the 2016 entry.

## Part A - the exact 2016 entry

**Where.** Hauer & Kondrak, *Decoding Anagrammed Texts Written in an Unknown
Language and Script*, TACL 4 (2016), ACL Anthology Q16-1006, p. 84, section
5.4 ("Decipherment Experiments"), sentence:

> "The first line of the VMS (VAS92 9FAE AR APAM ZOE ZOR9 QOR92 9 FOR ZOE89)
> is deciphered into Hebrew as ...", with footnote 5 "Hebrew is written from
> right to left."

The VMS line is exactly `voynich.now` f1r.1 (sha256
`d919262e...` matches the pin in the Codex study): `VAS92.9FAE.AR.APAM.ZOE.ZOR9.QOR92.9.FOR.ZOE89`.

**What is printed.** `pdftotext -bbox` on page 84 gives the ten Hebrew words
with coordinates. Read in x-order (left to right, line 1 then line 2):

```
אנשיו עלי ו לביחו אליו איש הכהן לה ועשה
המצות
```

with the word of the second line alone at the left margin. Reversing every word
(the extractor emits Hebrew in visual order) gives the printed sequence. It is
exactly the reverse of the 2018 Moment quotation with one letter changed:

| | sequence (logical order) |
|---|---|
| 2016 print, reversed | המצות ועשה לה הכהן איש אליו **לביחו** ו עלי אנשיו |
| 2018 Moment | המצות ועשה לה הכהן איש אליו **לביתו** ו עלי אנשיו |

The two versions therefore contain the same ten words (the 2016 x-order equals
the reverse of the 2018 list up to a single letter, checked exactly in
`data/part_a_results.json`). Only one position differs: the word aligned with
QOR92, where the 2016 PDF prints a ḥet and the 2018 interview prints a tav
(sign 2: ח vs ת).

**Attributing the two differences.**

1. *Word order.* The 2016 Hebrew run is laid out left to right (the overflow
   word sits at the left margin of the next line, x = 313 pt, the column's left
   edge), and its x-order is the mirror of the 2018 sentence. This is a
   direction/presentation fact, not a difference between two decipherments.
   The Moment text quotes the sentence in normal Hebrew RTL order.
2. *The letter.* Pre-registered tests:
   - T1 (WLC, all 39 books): `לביתו` occurs **21** times, `לביחו` **0** times
     (same counts with final forms merged).
   - T2 (character trigram over the 34 non-held-out books): log10 P(tav
     version) - log10 P(ḥet version) = **+3.62**, far above the pre-registered
     +1 threshold.
   Both tests support the tav form. The paper and the interview both mention
   "spelling corrections" made to the output, which fits a one-letter manual
   correction. The exact cause (correction before the 2016 print, after it, or
   a different run) cannot be proven without the authors' decoder output or
   working file, which are not public. The Codex protocol itself lists this as
   unavailable.

**Verdict A.** The exact 2016 entry is found and pinned. The letter difference
is attributed to a single-sign correction with supporting lexical and model
evidence, but not proven. The order difference is attributed to typesetting.

## Part B - predicting a passage without choosing anagrams

**Data and key.** `voynich.now` (Currier) f1r lines 2-28; the four Moment
keys (27 forms) from the Codex `keys.csv`, mapping 14 of the 35 Currier signs.
WLC lexicon from openscriptures/morphhb: 29,469 distinct forms in the 34 books
used by the Codex study (identical count to theirs), 27 and 22 form conventions.

**Groups.** 205 words, 142 distinct first occurrences (excluding repeats and the
ten example words), 64 contain a sign outside the key, 78 are fully determined,
45 have a bag common to all four keys.

**Pre-registered statistics** (no anagram: the ordered string is checked against the lexicon):

| statistic | observed | null median | p (one-sided, 999 permutations) |
|---|---:|---:|---:|
| E27 exact ordered hits | 7 | 7 | 0.504 |
| E22 exact ordered hits | 9 | 8 | 0.488 |
| B27 bag hits (replication) | 26 | 23 | 0.287 |
| B22 bag hits | 28 | 22 | 0.192 |

The bag replication matches the Codex study (26/45; their permutation count
289/999 corresponds to p = 0.289). The exact-order test is at chance. All-39-book
sensitivity: E27 = 10, E22 = 12, B27 = 29, B22 = 32, same magnitude.

**First line, no anagram (C2).** Under the four keys, the ten VMS words map to
strings such as `VAS92 -> צהמות` (vs המצות), `APAM -> הןהכ` (vs הכהן),
`QOR92 -> בילות` (vs לביתו). Exact matches: 2 of 10 (solutions 1-2) or 3 of 10
(solutions 3-4); bag matches: 10 of 10. The pre-registered gate required 8/10
exact, so the published line itself is anagram-dependent. The same test with
the reversed alignment gives 0/10 exact and 0/10 bag, which shows the alignment
is not arbitrary.

**Anagram freedom.** Under the 34-book lexicon, 8 of the 10 published words
have at least two lexicon anagrams (e.g. אנשיו has 10, אליו 7, איש 5, ועשה 5,
עלי 4, לביתו 3); the product of the choices is 42,000. The anagram step is
therefore not determined by the key and the lexicon alone.

**Controls.** Positive control: 500 WLC words over the 14 key letters, encrypted
with the inverse key, were recovered exactly 500/500, so the mapping code is
correct. Transport pages (diagnostic only): f1v 6-8 exact hits of 38 determined,
f75r 8-10 of 54.

## What is established, what is missing

Established:
- The exact 2016 entry and the exact 2018 quotation; the ten words agree as a
  multiset, differ by one sign value, and are printed in mirrored order.
- The four published keys are anagram keys: they reproduce the ten published
  words as bags (10/10) but not in order (2-3/10).
- On the rest of f1r, the key's exact ordered predictions are at chance in both
  form conventions; even bag coverage is at chance.

Missing:
- The authors' decoder output/working file and the exact Tanach edition and
  preprocessing; without them the ḥet/tav correction cannot be attributed
  definitively.
- A mapping for the other 21 Currier signs; with 14/35 signs, most words
  (64/142 distinct groups) cannot even be tested.
- An independent, externally confirmed Hebrew reading.

Why no further progress from text alone: the only testable object is a partial
anagram key. Exact prediction is at chance, bag prediction is at chance, and
the published example itself needs anagram choices (42,000 combinations for ten
words). Any further "reading" would have to select anagrams after seeing the
lexicon, which is exactly the move Q42 forbids.

## Conclusion

Q42 is **closed negatively for the prediction requirement** and **answered for
the 2016 entry**: the entry is identified, the discrepancy is one letter plus a
mirrored presentation, and the letter is best explained as a correction, not
as a second reading. A one-letter correction does not produce a predictive
key, as the Codex study anticipated and as the pre-registered test confirms.

## Files

- `src/build_lexicon.py` - WLC lexicon builder.
- `src/part_a.py` - page-84 reconstruction, lexical counts, trigram model.
- `src/part_b.py` - key application, permutation null, controls.
- `data/` - Q16-1006.pdf/.txt, page84.bbox.html, voynich.now, keys.csv,
  wlc_lexicon.json, morphhb.zip, part_a_results.json,
  part_b_results.json, part_b_stdout.txt.
- `PRE-REGISTRATION.md`, `REPORT.md` (this file).
