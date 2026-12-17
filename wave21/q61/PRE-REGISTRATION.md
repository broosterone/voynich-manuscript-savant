# Pre-registration - Q61 (zodiac: label form vs ring; figure stance)

Date: 2026-12-17, 03:10 Europe/Ljubljana. Author: Q61 research subagent (wave21/q61).
Written before any statistic on label form or length was computed in this folder.

## Question

Q61 of the open-questions map, from `docs/PISTES.md` (Mots et dessins), summarising the
Codex study `research/2026-12-11-zodiaque-anneaux`:

> Zodiac: no link between label form and ring of its figure; figure stance varies too
> little within a page to test.

Two parts: **A** - is a zodiac label's form related to the ring its figure sits on?
**B** - can figure stance (dressed vs naked) be tested against label form?

## Already inspected before this registration (honesty note)

- The Codex protocol, report and RESULTATS.json were read (published results: 290 labels,
  107 inner ring, 183 elsewhere; best unit "fin edy" p = 0.50; length 6.08 vs 6.92 signs,
  p = 0.0028; stance test 27 labels, p = 0.13, power 23 % at 40 %/5 %).
- The ring inventory was rebuilt in `src/parse_rings.py` from the shared ZL3b-n.txt with
  the Codex keyword mapping. Counts only: 298 labels on the 12 pages (108 inner, 190
  elsewhere, 1 central star), 290 readable after exclusions, identical to the Codex
  numbers. No form or length statistic has been computed yet.
- Stance words in the transcriptions were inventoried: only f71v comments mention
  "naked"/"clothed" ("One is naked, four are clothed" inner/middle ring; "Two are naked,
  eight are clothed" outer ring). IT2a and GC2a contain no ring comments.
- No other transcription carries ring assignments (IT2a has no comments; GC2a has Lz
  labels but no ring comments). Ring data therefore exist only in ZL.

## Data

- `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt` (shared, read-only),
  zodiac pages f70v2-f73v, label loci tagged Lz.
- Ring assignment from the transcriber comments (same mapping as Codex `zodiaque.py`):
  inner / outer / middle / top row / central. Central excluded.
- Primary contrast: **inner ring (107 readable labels) vs the rest (183)**.
- Secondary (reported only): inner vs middle vs outer, top row excluded (5 labels).

## Units and normalisation (fixed now)

- Label text is cleaned as in B2: remove comments, resolve `[a:b]` to `a`, drop braces,
  split on '.' and whitespace, keep only labels whose every word matches `[a-z]+`.
- First word w. Units: `mot w`, `debut w[:k]` and `fin w[-k:]` for k = 1, 2, 3.
- A unit enters a test only if at least 5 labels carry it (Codex rule).

## Registered tests

Permutations always redistribute the ring (or stance) label **within each page**, 10,000
draws, seed 20261217 (A1 uses 5,000 to match Codex exactly). Two-sided unit p-values use
the hypergeometric distribution as in the Codex code.

- **A1 (replication of Codex `max-unit`).** Statistic = max over units of
  -log10(two-sided Fisher/hypergeometric p). Report the top unit, its carriers, and p.
  Decision "link" if p < 0.025 (Codex rule).
- **A2 (new, aggregate).** For each unit compute the hypergeometric z-score of ring
  association; statistic S = sum of z^2 over units. This aggregates weak effects over all
  units instead of the maximum. Decision "link" if p < 0.025.
- **A3 (length).** Mean number of signs, inner minus rest. Two-sided within-page
  permutation p. Decision "length differs" if p < 0.025. Supportive (reported, not
  decisive): exact two-sided sign test of "inner mean shorter than rest" over the 12
  pages; same test for number of words per label.
- **A4 (layout diagnostic, descriptive only).** For every label, angular gap in clock
  minutes to its nearest neighbour on the same ring; Spearman correlation between length
  and gap within ring (lengths permuted within page and ring). Also mean gap per ring.
  This cannot decide the layout explanation (ring radii are not in the text) but shows
  whether space per label tracks length at all.

Confirmatory family = A1, A2, A3. With three tests the Bonferroni threshold is 0.0167;
each raw p is reported and the conclusion states which threshold it clears.

## Controls and power

- Power (A1 and A2): a synthetic unit is added, carried by p1 of the smaller class and
  p0 of the larger, levels (0.40/0.05), (0.25/0.05), (0.15/0.03); 200 trials, 300
  permutations per trial. This is the positive control that the machinery detects a real
  injected link.
- Negative control: the whole procedure run with the ring permuted **across pages**
  (destroying the within-page stratification) is reported alongside, to show what the
  stratified test is protecting against. Descriptive.

## Part B (stance) - feasibility, no manuscript statistic registered

- Compile every stance statement in the transcriptions and compare with the Codex reader
  annotations where they overlap (f71v totals).
- Power extrapolation (design calculation on the real 290-label unit matrix): for k
  mixed pages and n labels, assign stance at random (minority share 0.3), inject the
  same synthetic unit, and measure the max-unit power. Report k = 2 (the two pages Codex
  found mixed, n = 27), k = 5 and k = 12 (all pages, n = 290).
- Decision rule for the report: part B stays open unless power at 40 %/5 % reaches 0.8
  for a realistic mixed sample. If it does not, state exactly what is missing.

## Known limitations before calculation

- One transcription carries rings; Takahashi and v101 cannot verify them.
- Ring comments are prose: a misassigned group is possible. Counts match the Codex
  protocol exactly (108/190), which is a consistency check, not proof.
- Clock positions are approximate ("that of nymph (approx)").
- Stance is a drawing property; transcriptions mention it only in passing for f71v.

## Addendum (2026-12-17, after A1-A4, before any IT ring statistic)

**New fact recorded before this addendum.** The zodiac Lz label inventory of IT2a is
identical to ZL3b's: 299 loci, same (page, locus) set and same order (script comparison
of the two shared files). Takahashi carries no ring comments, but every IT label sits at
a locus whose ring is known from ZL. Ring assignment can therefore be transferred by
locus, and the label-form test can be repeated on an independent reading of the text.

**Registered IT replication.** Transfer the ZL ring to IT by (page, locus). Keep IT
labels whose words all match `[a-z]+` after the same cleaning. Run A1 (max-unit, 5 000
permutations), A2 (sum of z^2, 10 000) and A3 (length in signs, 10 000) with identical
definitions, seed 20261218.

**Decision.** The conclusion "no link between label form and ring" replicates if IT A1
and A2 give p > 0.025. A length difference replicates if IT shows the same sign as ZL
(inner ring shorter) and is reported with its p. If any IT test gives p < 0.025, the
Codex conclusion does not replicate and the report says so.

**Limit.** The ring annotation is shared with ZL, so this replicates only the text
reading, not the ring assignment. IT and ZL also share the label segmentation.

## Addendum 2 (2026-12-17, before any IT ring statistic)

The first IT pass with the `[a-z]+` readability rule gave **0 readable labels out of 299**:
EVA-T uses digit signs (0-9) and capitals, which the rule rejects. Counted only, no
statistic was computed. Registered variant: an IT label is readable if all its words
match `[a-zA-Z0-9]+`. Under this rule all 299 IT labels are readable. The unit family
(first word, prefixes and suffixes of 1-3 signs) is unchanged, applied to EVA-T strings.
This is a transcription-alphabet adaptation, not a change of the test.
