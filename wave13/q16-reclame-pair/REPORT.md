# Q16 - The reclame pair: can a repetition imposed by the book's manufacture be found?

**Résumé (français).** La question Q16 demande si l'on peut trouver une paire de passages écrite deux fois pour une raison matérielle (réclame, feuillet dupliqué), afin d'obtenir deux écritures d'un même passage choisies sans leur ressemblance. Nous avons testé les 14 transitions de cahiers conservées des deux côtés, sur les trois transcriptions ZL3b, IT2a et GC2a, avec des contrôles par paires croisées. Aucune transition ne répète même un seul mot du début du cahier suivant à la fin du précédent ; le plus long passage répété de tout le manuscrit transcrit fait 15 mots et se trouve dans la séquence « en clé » de f57v.2, sur une seule ligne. Aucune paire imposée par la fabrication n'est trouvée dans le texte transcrit. La vérification matérielle des marges inférieures exigerait une imagerie UV/IR.

## 1. Question and source

Q16 of the open-questions backlog (`wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, row Q16), from `docs/PISTES.md` of [alxbouchard/voynich-research](https://github.com/alxbouchard/voynich-research), entry "Après l'étude 147" (2026-12-15):

> Une répétition imposée par la fabrication matérielle du livre, par exemple une réclame, donnerait deux écritures d'un même passage choisies sans leur ressemblance. Peut-on trouver une telle paire ?

A reclame (catchword) is the short copy of the first word(s) of the next quire written at the bottom of the last verso, to guide the binder ([IRHT](https://lemo.irht.cnrs.fr/45/enjeux-scientifiques.htm); [Leiden glossary](https://digmanclass.universiteitleiden.nl/glossary/)). The pair would be valuable precisely because it is selected by position, not by graphic resemblance - the weakness that stopped the contrepartie study 147.

Related Codex studies, fetched as context (kept in `data/`):

- `docs/PISTES.md` (S147 entry) - the question itself.
- `research/2026-12-15-contrepartie/RAPPORT.md` (study 147) - the pair-selection problem.
- `research/2026-12-15-reclames/RAPPORT.md` and `PROTOCOLE.md` (study 148) - a visual search of the lower margins; no reclame was identified, and one apparent pair was explained by a sheet overlap (the words near the blue on f101v/102r are in fact the end of f103r line 53, `lchedy.loty`).
- `research/2026-12-15-reclames/resultats/gatherings.csv` - the 20 quire positions, from Davis/Zandbergen.

My contribution is the text-side test: if a reclame (or any manufacture-imposed duplicate) was copied into the text, it must leave a measurable repeat at a junction fixed in advance.

## 2. Data

Shared read-only transcriptions (`/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/`), IVTFF 2.0:

| File | Alphabet | Pages | Tokens (after fixed tokenisation) |
|---|---|---|---|
| ZL3b-n.txt | EVA (ZL) | 226 | 38,994 |
| IT2a-n.txt | EVA-T (IT) | 225 | 37,886 |
| GC2a-n.txt | v101 (GC) | 225 | 40,643 |

Quire map: from `gatherings.csv` of the Codex repo, encoded in `src/quire_map.py`; each quire end and next start was checked against the CSV's own columns before the tests. Fourteen transitions survive on both sides:

| Transition | Seam pages | Transition | Seam pages |
|---|---|---|---|
| 1→2 | f8v / f9r | 9→10 | f68v1 / f69r |
| 2→3 | f16v / f17r | 10→11 | f70v1 / f71r |
| 3→4 | f24v / f25r | 11→12 | f72v1 / f73r |
| 4→5 | f32v / f33r | 13→14 | f84v / f85r1 |
| 5→6 | f40v / f41r | 14→15 | f86v3 / f87r |
| 6→7 | f48v / f49r | 19→20 | f102v1 / f103r |
| 7→8 | f56v / f57r | | |
| 8→9 | f66v / f67r1 | | |

Not testable: 12→13 (end of quire 12 lost), 15→16 and 17→18 (quires 16 and 18 lost), and the end of quire 20 (no successor).

Tokenisation (`src/parse_ivtff.py`, fixed before any test): split on `.`, `,`, `<->`; remove `<!...>`, `<%>`, `<$>`, `{...}`; `[a:b]` keeps `a`; remove `? ! * ' "`.

## 3. Pre-registration

Full text and thresholds in `PRE-REGISTRATION.md` (frozen before any similarity was computed):

- **T1 (primary)**: m(b) = longest exact match (≤10 tokens) between the end of quire N and the start of quire N+1. Null N1 = all 292 non-adjacent ordered quire pairs; N2 = same-Currier-language pairs. A candidate needs m ≥ 3, p ≤ 0.01, p2 ≤ 0.05 and IT corroboration p_IT ≤ 0.05. Global test: sum of m over the 14 true pairs against 10,000 random 14-subsets.
- **T2 (secondary)**: same with ≤1 mismatch (m1), candidate needs m1 ≥ 4.
- **T3 (secondary)**: page-level catchwords - last 5 tokens of a page against the first 5 of the next page, against all non-consecutive page pairs.
- **T4 (descriptive catalog)**: all maximal exact repeats ≥ 8 tokens; classify by page/quire relation; shuffle-within-line null (200 shuffles).

Exploratory additions made after the pre-registered tests, clearly labelled below: seam-page longest common substring, cross-page n-gram sharing, fuzzy page-pair scan, and a four-image visual spot check.

## 4. Results

### 4.1 T1/T2 - quire seams (pre-registered)

All 14 true transitions, in all three transcriptions, give **m = 0 and m1 = 1**:

- ZL: the 292 control pairs give m = 0 in 292/292 cases (max 0), m1 = 1 in 292/292 (max 1).
- IT: identical (292/292 at m = 0; 292/292 at m1 = 1).
- GC: identical.
- Global statistic: S = 0, permutation p = 1.0 (10,000 random 14-subsets of the control m values all sum to 0).

No transition reaches the pre-registered threshold: no reclame pair at any seam. Even a **one-word** reclame is excluded at the exact seam: the last token of quire N never equals the first token of quire N+1 in any of the three transcriptions.

For context, the last tokens of the quires are e.g. `...dain chear daiin` (f8v), `...sokar oaorar` (f16v), `...qoor cheol` (f102v1); the next quires start e.g. `tydlo choly cthor...` (f9r), `fshody daram ydar...` (f17r), `pchedal shdy ytechypchy...` (f103r).

### 4.2 T3 - page-level catchwords (pre-registered)

| Transcription | Consecutive page pairs | Control pairs | Control m = 0 / 1 | Consecutive pairs with m ≥ 1 |
|---|---|---|---|---|
| ZL | 223 | 49,729 | 49,722 / 7 | **0** |
| IT | 223 | 49,729 | 49,727 / 2 | **0** |
| GC | 223 | 49,729 | 49,725 / 4 | **0** |

Across all 50,850 ordered ZL page pairs, only 7 have the last token of one equal to the first token of another, and none of them is a consecutive pair. No page-level catchword repetition exists in the transcribed text.

### 4.3 T4 - long repeated passages (pre-registered catalog)

- ZL: **6** maximal non-overlapping exact repeat pairs ≥ 8 tokens; longest **L = 15**; histogram 8-9: 5, 13-19: 1. All six are on the same line, f57v.2, at distances 17/34/51 tokens.
- IT: **4** pairs, longest L = 12; histogram 8-9: 2, 10-12: 2. All on f57v.2.
- Shuffle null (200 within-line shuffles): maximum repeat length 0 in every shuffle (p95 = 0, median 0); count of repeats ≥ 8 = 0 (p95 = 0).
- Reclame-configuration hits (one occurrence within the last 10 tokens of a quire, the other within the first 10 of the next): **0**.
- No repeat crosses a page boundary at all - hence no bifolium duplication, no duplicated page, no cross-quire duplicated passage.

f57v.2 is not running text: it is the "key-like" sequence line (`$Q=H`, "has 'key-like' sequences" in the ZL header), with single-character tokens and a period of 17. It is a deliberate periodic inscription, not two independent writings of a passage, and it is on one line of one page, so it cannot serve as a reclame-type pair.

### 4.4 Exploratory - how unique is the text? (n-gram sharing across pages)

| n | ZL shared across pages (max pages) | IT | GC |
|---|---|---|---|
| 2 | 2,694 (max 46) | - | - |
| 3 | 170 (max 5) | 135 | 153 |
| 4 | **1** (max 2) | 2 | 3 |
| 5 | **0** | **0** | **0** |

No 5-token sequence is repeated on two different pages anywhere in the manuscript, in any transcription. The single shared 4-gram in ZL is on f75v/f84r - both pages of quire 13, not a boundary. Consequence: a reclame of ≥ 5 words is impossible by construction, and a reclame of 3-4 words would have to be one of the very few globally shared short n-grams.

At the 14 quire transitions, the number of 3-grams shared between the two quires is 0-5 (5 at 13→14, itself a foldout junction; 2 at 3→4, 14→15, 19→20; 1 at 1→2, 2→3, 4→5, 7→8; 0 elsewhere); no shared 3-gram ever involves the actual seam pages (the last page of N and the first page of N+1).

Seam-page longest common substring (exploratory): maximum **2 tokens** over the 14 seams (1-2 tokens everywhere) - i.e. nothing beyond ordinary short vocabulary overlap.

### 4.5 Image spot check (exploratory)

I inspected the bottom 900 px (at 1500 px width) of four seam pages at IIIF (f8v 1006091, f16v 1006105, f66v 1006193, f102v1 1006253; files in `data/images/`): the text block ends and the lower margin is blank apart from faint stains and hairlines. No isolated word or short inscription in manuscript script is visible below the text. This is consistent with the S148 visual study; at this resolution and in visible light, erased or faded marks cannot be excluded.

## 5. Interpretation

No pair of the kind Q16 asks for was found in the transcribed text:

- No quire seam repeats even one token of the next quire's start (T1, all three transcriptions).
- No page-level catchword repetition exists (T3).
- The entire transcribed manuscript contains no repeated sequence of 5 or more tokens on two different pages (exploratory n-gram check), so no duplicated passage - reclame, bifolium or page - exists in the text at that length.
- The only maximal repeats ≥ 8 tokens are in the key-like periodic line f57v.2, on a single line of a single page.

Together with study 148's negative visual result, the most economical conclusion is that the workshop used numbered quire marks (found: 17 expected marks, 20 positions) rather than catchwords, and that no manufacture-imposed second writing of a passage survives in the readable text. The answer to Q16 is therefore negative as far as the text is concerned, and the pair cannot be used to validate the contrepartie reading method.

## 6. Limitations

- The transcriptions record the text, not the margins. An untranscribed catchword in a margin would be invisible to all text tests; only imaging can address it.
- Quires 16 and 18 are lost, the end of quire 12 is lost, and quire 20 has no successor: at most 14 transitions are testable, and a reclame on a lost leaf can never be paired.
- Foldouts have multiple panels, folds and out-of-frame areas (f84v, f86v3), and the transcription order there is the transcriber's, not necessarily the physical order.
- The "two writings of one passage" could exist with extensive respelling; the exact and one-mismatch tests at seams, and the 5-gram uniqueness, make this unlikely but do not formally exclude a heavily rewritten copy.
- GC (v101) uses a different alphabet and word segmentation; it is supportive only.
- The shuffle null for T4 is destroyed by within-line shuffling of a periodic sequence; it only shows the repeats are not ordinary local word clustering.

## 7. What image data would be needed

The visible-light, low-resolution search is already covered by S148 (111 lower bands = 109 verso photographs + rectos f67r and f103r; 44 details; no reclame). To go further one would need:

1. **Multispectral imaging of the lower margins** of the 14 quire-end versos (f8v, f16v, f24v, f32v, f40v, f48v, f56v, f66v, f68v1, f70v1, f72v1, f84v, f86v3, f102v1): co-registered UV fluorescence and IR reflectography at full resolution, to reveal erased or faded catchwords. Visible-light photos cannot prove absence. The IIIF image ids for these pages are listed in `data/resultats_gatherings.csv` (e.g. f8v = 1006091).
2. **Full-width, native-resolution strips** of the same bottoms (S148 used targeted crops; a reclame may be off-centre or right-aligned).
3. **The foldout bottoms** (f84v and the rosettes f86v panels) with the folds opened or separately photographed, since some areas may be folded or out of frame.
4. **For the lost quires (16, 18) and the lost end of 12**: nothing can be recovered for the left half of the pair; only the next quire's first page survives (f93r, f99r), so no pair is possible there.
5. **Any candidate mark**: a same-scale aligned comparison with the first line of the next quire (the registration method of S148: local-contrast correlations, e.g. 0.958/0.962 on a known control) plus ink/pen analysis, recorded before the comparison to avoid selection by resemblance.

## 8. Next test

- Acquire UV/IR imaging of the 14 seam bottoms and repeat the S148 protocol blind: record any marginal group before opening the next quire's first page, then compare.
- If a marginal group is found, test it against the 3-gram sharing inventory: only 170 3-grams (ZL) are shared across pages at all, so a 3-word reclame would be identifiable by elimination.
- Text side: the same test can be rerun on a transcription that includes marginal notes, if one becomes available.

## 9. Files and reproducibility

`src/parse_ivtff.py` (tokeniser), `src/quire_map.py` (boundaries, validated against the CSV), `src/extract_quires.py`, `src/language_labels.py`, `src/reclame_test.py` (T1-T3), `src/duplicate_scan.py` (T4), `src/fuzzy_page_scan.py` (exploratory), `data/*.json` (raw results), `data/resultats_gatherings.csv` (Codex quire data), `data/2026-12-15-*.md` (Codex reports). Random seeds are fixed (20261216). Commands: `python3 src/reclame_test.py <transcription> <label>`, `python3 src/duplicate_scan.py <transcription> <label> 200`.

## 10. Pre-registration deviations

None in T1-T4. The n-gram sharing table, seam-page LCS, fuzzy page scan and image spot check are post-hoc exploratory additions, reported as such; no threshold was changed.
