# Q48 · Two compatible tables, two lengths for one f68r1 inscription

**Study 88 revisit** - wave14/q48 - 2026-12-16 - Project *Voynich assault*.

## Résumé (français)

**Question.** Q48 : deux tables compatibles avec les mêmes exemples donnent encore des longueurs différentes pour une inscription de f68r1, et aucun mot n'a de traduction vérifiée. **Source.** docs/PISTES.md (Bilan 86-88) et research/2026-12-13-coupures-obligatoires de alxbouchard/voynich-research. **Données.** Transcriptions partagées ZL3b-n.txt et IT2a-n.txt (64 loci Ls par édition) ; les 128 entrées d'étiquettes stellaires (64 par édition) ont été vérifiées ligne à ligne ; l'échantillon en accord exact hors des 4 loci d'ajustement compte 41 loci et 43 groupes. **Méthode.** Énumération exhaustive des tables de code sans préfixe, largeur 1-3, contenant les neuf codes de la phase 40, à au plus 26 entrées, couvrant les 43 groupes sans reste (tables minimales). **Résultats.** 6 048 tables admissibles ; `octhey` y prend six découpages de longueurs 3, 4 et 5 (et non seulement 4 et 5) ; chaque table contient exactement un de `ct` ou `cth`, jamais les deux ; 11 groupes sur 43 seulement ont un découpage unique. Les éditions complètes ZL (1 662 tables) et IT (1 512 tables) donnent aussi les longueurs 3-5. Une table strictement bifixe est impossible. Le nombre 70 572 902 400 cité par le dépôt est le minimum de la famille ; la médiane vaut 355 687 428 096 000. **Limites.** Le modèle suppose des espaces entre codes entiers, sans signe muet, et une clé fixe ; aucune langue, aucun sens. **Prochain test.** Une lecture paléographique indépendante des tracés c-t-h (voir §6), puis un modèle de langue à alphabet vérifié.

## 1. Question and source

Q48 in the open-questions map: *"S86-88: two tables compatible with the same examples still give different lengths for one f68r1 inscription; no word has a verified translation."* Source: `docs/PISTES.md` (Bilan 86-88, dated 2026-12-13, repository state *open*), pointing to `research/2026-12-13-coupures-obligatoires/` (studies 86-88). The map marked Q48 as *not addressed* by waves 1-8.

The study asks what the spaces of the manuscript impose on a key, assuming each word is a concatenation of codewords of a uniquely decipherable code, and each space falls between whole codes. It found that two partial tables, both covering all 43 concordant star groups, disagree on the number of letters of `octhey` on f68r1.13 (`o·ct·h·e·y` = 5 vs `o·cth·e·y` = 4). Since no word has a verified meaning, the question is what remains determined about the segmentation itself.

## 2. Data and reconstruction

- Shared transcriptions, read-only: `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA) and `IT2a-n.txt` (EVA-T).
- Star-label loci: the 64 Ls loci per edition in f68r1/f68r2/f68r3, with line numbers from the Codex registry `voynich_phase40/results/all_star_labels.json`.
- **Independent check:** all 128 ZL/IT label records were re-read from the shared transcription files at the recorded line numbers; **128/128 match exactly** (`src/verify_labels.py`).
- Samples, all reconstructed from `manuscrit/labels.csv` and matching the Codex counts:
  - ZL, all loci: 60 clean loci -> **64 groups**;
  - IT, all loci: 64 loci -> **69 groups**;
  - exact ZL = IT agreement, anchors included: 45 loci -> **47 groups**;
  - agreement without the 4 phase-40 adjustment anchors (f68r1.15, f68r1.26, f68r2.19, f68r3.11): 41 loci -> **43 groups** (two loci have two groups: f68r2.25, f68r3.18).
- The four anchors are covered by **all** tables of the 43-group family, so the 47-group family is identical (verified directly).

## 3. Method

Model **M0**, the Codex's own constraint set (`extension.py`): codewords are strings over ASCII EVA characters (so `ch` is the two characters c·h), widths 1-3, the code is prefix-free, contains the nine phase-40 codes `a t y l o ch r d p`, has at most 26 entries, and every group of the sample is a concatenation of codewords with no remainder and no silent signs. Tables are **minimal**: every codeword occurs in the parse of at least one group (extra unused codewords change no segmentation). A prefix-free code parses each group in at most one way.

The enumeration is a complete depth-first search (`src/q48_stages.py`): at the first uncovered position, branch over every compatible codeword of length 1-3; if a codeword is already a prefix of the remainder it is forced. All metrics were computed by aggregating over the full solution set (no sampling).

The **pre-registration** (`PRE-REGISTRATION.md`) was written before the confirmatory stages; it records that a feasibility prototype for the primary enumeration had already been run, and it fixes the outcome classes (RESOLVED / NARROWED / UNCHANGED), the controls and the pass criteria. H2-H7 and C1-C4 were run after it.

## 4. Results

### 4.1 The two witness tables are reproduced

Both Codex tables occur in the exhaustive family: table I (19 entries, no `cth`) parses `octhey` as `o·ct·h·e·y` (5), table II (19 entries, `cth` instead of `ct`) as `o·cth·e·y` (4). The two tables differ only by `ct` vs `cth`.

### 4.2 The exhaustive family under M0 (43 groups)

**6 048** minimal tables satisfy M0. Sizes range from 19 to 26 entries (24 tables of size 19, 52 of 20, 28 of 21, 292 of 22, 664 of 23, 544 of 24, 1 028 of 25, 3 416 of 26).

For `octhey` the family produces **six distinct segmentations**, with three different lengths:

| segmentation | tables | length |
|---|---:|---:|
| `o·ct·h·e·y` | 612 | 5 |
| `o·ct·h·ey` | 1 104 | 4 |
| `o·ct·he·y` | 672 | 4 |
| `o·ct·hey` | 536 | 3 |
| `o·cth·e·y` | 1 668 | 4 |
| `o·cth·ey` | 1 456 | 3 |

So the Codex's two tables exhibit only part of the ambiguity: the number of letters is not just 4 or 5, it is **3, 4 or 5**. Among the 24 tables of the smallest size (19), 12 give `o·ct·h·e·y` and 12 give `o·cth·e·y`.

**Every** table contains exactly one of `ct`/`cth`: 2 924 contain `ct`, 3 124 contain `cth`, none both. The choice is a real binary structural fork, not a rare accident.

### 4.3 How much of the sample is determined

Only **11 of the 43 groups** have a single possible segmentation across all tables. The others have 2 to 11 possible segmentations (median 3); the worst is `ofcheor` with 11. Lengths are undetermined for 32 of 43 groups. Examples: `otys` is always 4, `ochory` 5, `darall` 6; `okos` can be 2-4, `todaraiily` 8-10.

### 4.4 Editions and anchors

- ZL alone (64 groups): 1 662 tables, `octhey` lengths **{3, 4, 5}** (4 segmentations), `ct` 824 / `cth` 838; 29 of its 64 groups are uniquely segmented.
- IT alone (69 groups): 1 512 tables, `octhey` lengths **{3, 4, 5}** (6 segmentations), `ct` 728 / `cth` 784; 21 of its 69 groups are uniquely segmented.
- Adding the 4 anchors: 6 048 tables, unchanged, lengths {3, 4, 5}.

Neither edition nor the anchors decide the length; each edition still leaves both `ct` and `cth` possible, in roughly equal numbers.

### 4.5 Other code classes (H2)

- **Suffix-free** (prefix-free after reversal): 29 964 tables, `octhey` lengths **{3, 4, 5}** -> UNCHANGED, 12 of 43 groups uniquely segmented. A structural asymmetry appears: no suffix-free table can contain `ct` (reversed `tc` would have the fixed code `t` as a prefix), so `cth` is present in 16 572 of them and `ct` in none. The segmentations are `oc·the·y`, `o·c·the·y`, `o·cth·e·y`, `o·c·t·he·y`, `o·c·th·e·y`.
- **Bifix** (prefix- and suffix-free): **no table exists** (0 solutions; the intersection of the prefix and suffix families is empty). Sketch of why: in a bifix code containing `o`, any codeword starting with `o` must be `o` itself (prefix), and any codeword ending with `o` must be `o` itself (suffix); every interior `o` of a group is therefore forced to stand alone, and the sample cannot be covered with the fixed codes. This is an exact impossibility for this family, not a failed search.
- **Maximality remark (exploratory):** no table of M0 can be a maximal prefix code: with at most 26 entries and `ch` (length 2) among them, the Kraft sum is at most 25/26 + 1/676 < 1. A saturated code is therefore out of reach in this model by construction.

### 4.6 Held-out `octhey` (H5)

Removing `octhey` from the sample gives 6 136 minimal tables covering the other 42 groups; 5 064 of them can parse `octhey`, with lengths **{3, 4, 5}** (same set). The exact segmentation set differs from the full-sample one: `o·ct·hey` is absent. This is not a contradiction: under the minimal-table convention, removing a word can exclude a table whose code `hey` was used only in that word. My pre-registered monotonicity expectation was wrong on this point; it is reported as such. The length set, the substantive metric, is unchanged.

### 4.7 Without the nine phase-40 codes (H7)

Dropping requirement 3 gives **83 969** minimal tables, and `octhey` then has 13 segmentations with lengths **{3, 4, 5, 6}**. The phase-40 code set therefore reduces the ambiguity but does not remove it.

### 4.8 Output-letter assignment counts (H6)

Table I has 19 entries: 9 fixed codes and 10 new ones, assigned injectively to 10 of the 17 remaining output letters: 17 x 16 x ... x 8 = **70 572 902 400**, reproduced exactly. Across the 6 048 tables this is the **minimum** (the 24 size-19 tables); the median and maximum are **355 687 428 096 000** (size >= 25 tables). The number quoted in the Codex report is thus the most conservative point of a wide range, not a typical count.

## 5. Controls

- **C1 (enumerator vs brute force):** on 200 random small binary instances (5 words of length <= 4, all candidate codewords of length <= 3, exhaustive subset enumeration up to 7 entries), the DFS solution set equals the brute-force set in **200/200** seeds (0 mismatches).
- **C2 (known-table recovery): UNRESOLVED.** The pre-registered 100-seed positive control (recover a random known table of 6-10 codewords from 20 generated words) was run twice; the main run was still executing after 10 CPU-minutes and a second bounded attempt after about 2, because most seeds explore up to the 200 000-node cap. Both were stopped without a result. A reduced 20-seed execution with a 30 000-node cap passed 20/20, but it does not meet the pre-registered 100-seed criterion, so no full pass is claimed. The enumerator is validated by C1 and C6, which cover the same risk (solution-set correctness and parse uniqueness).
- **C3 (decoys):** 200 random strings with the same length multiset and letters drawn i.i.d. from the sample's letter distribution: only **5/200** are feasible at all under M0 with the nine fixed codes (96-624 tables each, against 6 048 for the real sample). The real sample is not trivially segmentable like random strings; random decoys are mostly rejected by the fixed codes.
- **C4 (leave-one-out):** removing each of the 43 groups in turn (43 re-enumerations, 3 840-15 616 tables each), `octhey`'s length set stays {3, 4, 5} in **43/43** cases - no single group carries the ambiguity. In the same 43 runs the `ct`/`cth` fork also survives every removal (minimum 1 980 tables with `ct` and 1 860 with `cth`, both after removing `ofcheor`): no single star group decides it (`data/results_ct_leave_one_out.json`).
- **C5 (witness check):** both tables I and II found in the family - PASS.
- **C6 (extra, not pre-registered - independent verifier):** the Codex's own `inspect_code.py` was imported unmodified and applied to the 6 048 tables: **6 048/6 048** are uniquely decipherable (Sardinas-Patterson) and instantaneous; its `decompose` reproduces `o·ct·h·e·y` and `o·cth·e·y` for tables I and II; an independent dynamic-programming parser finds exactly one parse for all 260 064 (table, word) pairs. For 500 suffix-free tables the same checker confirms unique decipherability and suffix-instantaneousness (0 failures).
- **C7 (extra, not pre-registered - Codex hull):** running the Codex's own `hull.py` on the 43 groups (no width or nine-code restriction) gives a base of 43 pieces in free mode that keeps `octhey` atomic, and a prefix-mode base that parses it `o·cthey`; no internal boundary of `octhey` is forced by the raw sample. The `ct`/`cth` fork is created by the nine fixed phase-40 codes, not by the star groups alone.

## 6. Image-dependent part

The Yale IIIF crop for f68r1.13 (view 1006196, region 1440,880,496,304) was downloaded. Its SHA-256, `72ead3ae22ba4163c04db08fcb2052433c33decc38634896cace8dffaa585211`, matches the Codex's published fingerprint exactly, so the image bytes inspected here are the same as theirs. However, in this run I cannot reliably interpret glyph shapes from the image, so I make no visual claim.

What would be needed for the image side, and what it could and could not decide:
- An independent palaeographic reading of the f68r1.13 region at full resolution (and of f68r1.19 `otys`, f68r2.11 `shdar`, f68r2.14 `olcheesey`), with the coordinates above, to confirm that the group is the inscription beside the star and that its space-separated extent is `octhey`.
- Whether the written `c`, `t`, `h` are separate strokes or a ligature/composite is exactly what would inform the `ct` vs `cth` fork. The image cannot decide the *code* question: a scribe may write two codes close together or one code with a gap-like shape. Counting letters from a picture is not a decoding.

## 7. Limitations

- M0 assumes spaces between whole codes, no silent signs, one fixed key, and a prefix-free code. Real abbreviations, context-dependent signs or a grammar-assisted reading would break the premise (as the Codex's own protocol states).
- All 43 groups come from one folio cluster (f68r1/f68r2/f68r3), already examined by previous studies; there is no fresh reserve.
- Every count here is combinatorial; none assigns a meaning, a language or a translation. The premise that no word has a verified translation is unchanged.
- The minimal-table convention makes some comparisons non-monotone (H5).

## 8. Next test

1. Obtain an independent palaeographic record of the written forms in the four f68r loci (ligature or not, stroke order), without giving the reader the candidate tables.
2. Test whether any language model with a verified alphabet and independently established plaintext can read the 11 uniquely segmented groups (e.g. `otys`, `ochory`, `darall`) - if a reading exists, it must be consistent with those fixed cuts.
3. Extend M0 to a mixed star + prose sample with one table, and to suffix-free codes with the `o` boundary argument made explicit.

## Files

- `PRE-REGISTRATION.md` - hypotheses, decision rules, controls.
- `src/verify_labels.py` - data check against the shared transcriptions.
- `src/q48_stages.py` - enumeration, families, controls.
- `data/results_fams.json`, `data/results_c3.json`, `data/results_c4.json`, `data/results_ct_leave_one_out.json` - machine results (C2 produced no result file).
- `data/codex/` - copies of the fetched Codex source and data files.
- `data/images/f68r1_13.jpg` - Yale IIIF crop (hash-verified).
