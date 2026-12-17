# REPORT - Q1 open questions: inventory of alxbouchard/voynich-research

Workstream Q1, wave 9, Voynich assault, 2026-12-16. Files: `OPEN_QUESTIONS_MAP.md` (full table), `data/open_questions.json` (machine-readable), `data/docs/`, `data/repo/` (fetched sources), `data/filelist.txt`.

## Question

Inventory every open question and "next test" in the parallel project `alxbouchard/voynich-research` - not only the recent ones - deduplicate them, and state for each whether our project (waves 1-8) has addressed it, partially, or not at all. Rank the not-addressed ones by centrality to the manuscript problem.

## Method

- Full tree fetched from the GitHub API on 2026-12-16 (`data/tree-fresh.json`: 13,111 blobs, not truncated).
- Fetched and read: `docs/PISTES.md` (the repo's maintained open-lead register, 40 "Après l'étude" paragraphs plus 4 later sections), `docs/BILAN.md`, `docs/REPRISE.md`, `DECOUVERTES.md`, all 3 `SUITE.md`, the one `QUESTIONS.md`, all 4 `DECISIONS.md`, all 6 study `DECISION.md`, all 12 study `BILAN.md`/`BILAN_FINAL.md`, and all 333 `RAPPORT.md` files (363 files downloaded in total).
- No `QUESTIONS.md` exists besides `research/2026-12-16-physique-de-la-plume/QUESTIONS.md`; no top-level `SUITE.md` or `DECISIONS.md`.
- The 333 RAPPORT bodies were scanned for next-step markers (prochain test, test suivant, suite possible, piste, il faudrait, il manque, ...): 55 files contain such lines. Most restate a limit already summarised in PISTES.md. Only 7 were distinct enough to add as separate entries (R01-R07).
- **Dedupe rule:** PISTES.md is the repository's own deduplicated lead register, so it is the canonical spine (Q01-Q69). BILAN standing unknowns (B1-B6), SUITE/QUESTIONS tests (S01-S02) and RAPPORT-only next tests (R01-R07) were added only when not already represented. Duplicates are listed in section E of the map.
- **Our status:** `addressed` = one of our waves answers the same question; `partial` = a wave gives relevant evidence on a component but not the full answer; `not` = no wave bears on it. The mapping was checked against each wave's REPORT.md question and verdict (and against `wave7/p1-codex-package/TABLE-PISTES.md` for the pen-physics subset, which itself records 12 answered / 7 extended / 1 not replayed).

## Counts

- **84 distinct entries**: 69 from PISTES.md, 6 from BILAN.md, 2 from SUITE/QUESTIONS, 7 from RAPPORT bodies.
- Repository state: **78 open, 6 stopped** (stopped entries keep explicit restart conditions).
- Our status: **5 addressed, 47 partial, 32 not addressed**.
- Addressed: Q03 (wave6/x1), Q55 (wave5/c7), Q66 (wave1/e2 + wave2/e3), Q67 (wave3/c4 + wave3/c5 + wave5/c7 + wave8/h1), Q68 (wave4/d4 + wave3/b5 + wave4/d3).
- Of the 32 not addressed: **4 high centrality** (Q38, Q41, Q57, plus the standing unknown B6), **18 medium**, **10 low**.

## Top 10 unaddressed questions

Ranking rule: high centrality = directly constrains whether/how the text can be read (sign values, segmentation, key recovery); medium = constrains a hypothesis family, a verification method or an independent anchor; low = local, documentary or bookbinding detail. Standing unknowns B1-B6 are excluded from this actionable ranking and listed separately below.

1. **Q38 (H)** - Study 125: which sign repeats and keeps the same value across different words? A test must predict Hebrew controls and homophones. (We did not test sign-value stability; E3 only replicated a Currier A/B discriminant.)
2. **Q41 (H)** - Study 120: a true reading under free rearrangement must predict word correspondences without using internal order or choosing direction after the fact.
3. **Q57 (H)** - A repertoire with several spellings per word is not excluded; study 104 bounds only exact copies of precise texts.
4. **Q24 (M)** - Study 139: control the compatibility of all cuts at f56r, counting each sign exactly once.
5. **Q27 (M)** - Study 136: a table can leave several candidate rows for one form; how can the right row be chosen?
6. **Q11 (M)** - Study 152: can each of the ten double inscriptions and nine isolated signs of 75v/76r be linked to a part of the text?
7. **Q10 (M)** - Study 153: what share of the 187-EVA-character block regularity survives the choice of cuts and units?
8. **Q17 (M)** - Study 146: an optional substitution should leave a precise loss in the replaced graphy; can the right counterpart be identified among competitors on known witnesses?
9. **Q22 (M)** - Study 141: a dose repeated several times in one preparation would give a prediction less dependent on the last word's position.
10. **Q65 (M)** - Independent palaeography of the discriminating loci, without giving the evaluator the wanted word.

Honourable mentions (next in the medium tier): Q48 (two compatible tables give different lengths for one f68r1 inscription), Q32 (glyph spotting without EVA needs a true absence-of-duplicate control), Q28 (earlier anticipation of a shortening is possible).

Standing unknowns (B1-B6), not ranked above: unknown language, unknown function of the graphic units, unknown linguistic status of the spaces, unknown presence of a recoverable message, unknown coding mechanism, and unknown meaning of the studied words. Five have partial evidence from our waves; **B6 (word meaning) is the only one no wave bears on at all**.

## What this map does not say

- `partial` is not `addressed`: it records that a wave touched a component, and the Note column says exactly which. For example Q60 (label/object association) is partial only because we catalogued labels and registers, not because we linked labels to objects.
- The six standing unknowns remain the honest frame: the language, the function of the graphic units, the linguistic status of the spaces, the presence of a recoverable message, the coding mechanism and the meaning of words are all still undetermined (B1-B6). Our waves constrain hypothesis families but decide none of them.
- The count of 84 is the count of distinct entries extracted by the stated rule from the named documents. PISTES.md is a human-curated register and may itself merge or omit sub-questions; the 7 RAPPORT-only entries show that it is not exhaustive.
- Dates are the dates carried by the source paths or by the register; some repository directory names are dated after PISTES' own 16 December 2026 state date (`docs/JOURNAL.md` lists changes), and I report them as written rather than guessing their chronology.
