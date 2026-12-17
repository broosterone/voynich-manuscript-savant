# Q43 pre-registration - closing S115 ("a lead that keeps only lengths does not provide a reading")

Subagent Q43, wave 19, 2026-12-17. Folder `wave19/q43/`.
Written and saved BEFORE any statistic below was computed. No word is assigned a meaning.

## Question (from wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md, Q43)

> S115: a lead that keeps only lengths, or chooses several conventions after the fact,
> does not provide a reading.

Source entry: `docs/PISTES.md` "Apres l'etude 115" (fetched copy `src/PISTES.md`, sha256 30f5064a...),
listing `research/2026-12-14-herbier-en-vers/BILAN.md` and `RELECTURE.md` (fetched copies, hashed in REPORT.md).
Our relevant wave: wave8/h2-length.

S115 in one sentence: f84v.23-32 has exactly the word counts of *Macer Floridus* betony
verses 441-450 (7,6,6,6,6,6,6,6,7,7), the only 10-line length match among 2,371,208 pairs,
but at f84v.28 the same group `shedy` appears twice where the edition has two different
words. Q43 asks whether such a length-only lead can ever become a reading.

## Data

- `ZL3b-n.txt` (EVA), `IT2a-n.txt` (EVA-T): shared read-only corpus, IVTFF. Hashes in REPORT.md.
- `data/vers.tsv`: Macer Floridus line index from alxbouchard/voynich-research
  (`research/2026-11-18-opcheor-paralleles/latin/vers.tsv`, sha256 ccbb4145...). Fields:
  notice, title, rang_du_vers, numero_dans_la_source, premier_mot_notice, dernier_mot_notice, texte_edite.
  Verse word count = dernier_mot_notice - premier_mot_notice + 1.
- Repo saved results fetched for cross-check only (`data/resultats_*.csv`): limits.csv,
  ten.csv, witness.csv. They are not inputs to our tests.

Parsing rules fixed here: a manuscript word boundary is any `.` (certain) or `,` (uncertain)
separator; a comma vector decides each uncertain separator (0 = join, 1 = split). Groups are
taken literally (no multigraph merging, no case change needed); a group containing `?` is
anonymous and never equal to anything. P0 lines only; windows never cross a face.
Verse windows never cross a notice. Latin words are the whitespace tokens of
`texte_edite`, lowercased, stripped of `[,;.:?!]`; their count must equal the span count
(asserted; aborts the run otherwise).

## Test A (primary): can ANY orientation convention give a consistent reading?

The length-matching segmentation of f84v.23-32 (ZL: split f84v.23, join f84v.24, split f84v.25;
IT: literal) gives 61 groups against the 61 words of verses 441-450. A convention is a vector
o in {0,1}^10: o_j = 0 aligns line j direct, o_j = 1 aligns it reversed (group i <-> word n_j-1-i).
For each o, a group form g is *conflicted* if its occurrences map to at least two distinct
normalised Latin words. Statistic C(o) = number of conflicted group forms.

- Enumerate all 1,024 o (per transcription), report C_min = min_o C(o), the number of o with
  C(o) = 0, and the per-line breakdown for the best o.
- If several comma vectors match the lengths (Test C), take the minimum of C_min over them
  (most favourable to the hypothesis).
- Positive control: encode verses 441-450 with a random simple substitution (100 seeds, each
  Latin word -> one token, injective), run the same procedure, and require C_min = 0 with the
  true orientation recovered in 100/100 trials. This shows the statistic does not create
  conflicts by construction.

Pre-registered prediction and decision rule: we expect C_min >= 1 for every transcription.
- If C_min >= 1 and the control passes: the length-only lead admits no reading under ANY
  orientation convention -> the "only lengths" branch of Q43 is established on the single
  best candidate; what is missing to reopen is not more text but an external element that
  fixes the conventions (a second copy, a gloss, a dated key).
- If some o has C(o) = 0: report that o, its mapping, and whether it is non-trivial
  (has at least 3 repeated groups with consistent readings) before any interpretation.

## Test B (secondary): is a 10-line length match surprising by chance?

Manuscript windows: every P0 line start with 9 more consecutive P0 numbers on the same face
(both transcriptions pooled, as in S115's 2,371,208 pairs). Verse windows: every start inside
one notice with 10 verses available (and, separately, the S115 restriction to 18 available,
1,052 starts). Count pairs whose 10 line lengths equal the 10 verse word counts exactly,
under (i) the literal segmentation (commas joined) and (ii) the maximum over comma vectors
per line (an upper bound, most favourable to the hypothesis).

Null: 200 permutations of the verse order within each notice (notice boundaries preserved),
same counting. Report observed, null mean, sd, max, and p = (1 + #{null >= obs}) / (1 + 200).

Decision rule: if p > 0.05 the length coincidence is not distinguishable from chance and
carries no evidential value. If p <= 0.05 the coincidence is rare, but Test A still decides
whether it can be a reading - rarity alone is not a reading (the S115 protocol's own rule).

## Test C (descriptive): how many conventions match?

For each of ZL and IT, on f84v.23-32 and on the 18-line window f84v.23-40: count commas k,
enumerate all 2^k vectors, and count vectors that match the corresponding verse counts
(10 and 12 first lines respectively). Also, from the repo's witness.csv, record the in-budget
comma vectors already reported for the three f81r pairs (3, 1, 1 out of 256).

## Test D (descriptive): link to our H2 and H1 results

Quote our wave8/h2-length verdict (length explains 14% of the glyph-boundary dependence; NOT
LENGTH-MEDIATED) and wave8/h1-line-filling (packing through lengths does not reproduce the
boundary MI). No new computation.

## Scope limits fixed in advance

- Only ZL and IT (GC is a different alphabet and is not used for length counts here).
- The betony alignment is the one S115 singled out; we do not search for other plant matches.
- No probability is attached to "the same text was intended"; all statements are about
  what the conventions force.

## Files

`src/` fetched source documents; `data/` fetched tables; `src/q43.py` our code; `data/q43_out.json`
all computed numbers; `REPORT.md` the report.
