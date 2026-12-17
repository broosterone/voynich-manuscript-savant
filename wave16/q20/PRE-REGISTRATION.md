# Pre-registration - Q20: closing the circle-presence association

Date: 2026-12-16. Written **before** any SDR count or line-level statistic was
computed on the data. Workstream Q20, Voynich assault. Folder: wave16/q20/.

## Question (as recorded in wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md)

Q20, from docs/PISTES.md (Après l'étude 143), repo state open:
"S143: close the circle-presence association; attributing lines of one folio
to different hands offers a separate graphical verification."

Source study: alxbouchard/voynich-research, research/2026-12-15-astres-et-humeurs/
(RAPPORT.md, HISTOIRE.md, PROTOCOLE.md, METHODS.md, notices.csv, sources.csv).
The study tested whether recurring words of a real XVth-c. health manual
(Penn LJS 463 and Heidelberg cpg 291: one word per planet image, one per
planetary affinity at the end of each sign notice, one per temperament) can be
matched, by pure co-occurrence, to whole words repeated across Voynich zodiac
circular texts. Its main table AT requires 5 distinct Voynich words, each
present in every sign of its role's sign set:

- T_fle {CA, LE, SC, PI}; T_mel {TA, GE, VI}; A_luna {AR, CA, SC};
  A_merc {GE, SA}; A_venus {TA, LI}.

The study itself concluded that the fit is very weak and closed the dictionary
lead ("Je ferme cette piste de dictionnaire par simple cooccurrence sur les
signes"). Our contribution is an independent, pre-registered selectivity audit
of that association, plus the separate line-level hand check it asks for.

## Data

- /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt (EVA, ZL 3b)
- /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt (EVA-T)
- Circular loci only: any locus whose IVTFF code kind is 'C' (e.g. @Cc), on
  the zodiac pages f70v1, f70v2, f71r, f71v, f72r1-3, f72v1-3, f73r, f73v.
  Figure legends (L), radial text (R) and Latin alphabet material are excluded.
- Sign -> panels map taken verbatim from the Codex notices.csv (fetched
  2026-12-16): AR f70v1+f71r; TA f71v+f72r1; GE f72r2; CA f72r3; LE f72v3;
  VI f72v2; LI f72v1; SC f73r; SA f73v; PI f70v2.
- Token cleaning identical to wave4/d4-scribes/src/ivtff.py (documented rules:
  comments and markers removed, first bracketed alternative, uncertain readings
  kept, only [a-z]+ tokens kept).
- A word is "present in sign s" if it occurs at least once in the circular
  text of any panel of s.

## T1 - Selectivity of the circle-presence association

Models, all fixed before running:
- **joint (primary)**: presence requires the word in sign s in BOTH editions.
- **zl_only / it_only (secondary)**: presence in that edition alone.

Statistics:
1. At the identity assignment: candidate count per role, the candidate words,
   and the exact number of complete AT tables (5 distinct words, one per role).
2. Over all 2! x 8! = 80,640 reallocations of sign inventories (names swapped
   among the two double signs AR, TA, and among the eight single signs), the
   fraction that keep at least one complete AT table (SDR). The Codex study
   reports 49,488/80,640 (61.4 %) on its own extraction.
3. Exclusive variant: a word must appear in exactly the required signs (no
   other sign), same SDR count.
4. Local control: keep the other sign inventories fixed and permute the five
   f72 signs GE, CA, LE, VI, LI (5! = 120). Codex reports 96/120.
5. Random role-set control: 200 random 5-role tables with the same sign-set
   sizes (4,3,3,2,2), evaluated on a fixed random sample of 500 of the 80,640
   reallocations; report median and 5th/95th percentiles of the pass fraction.

Decision rule (fixed): the AT association counts as **selective** only if its
pass fraction is below the 5th percentile of the random role-set control AND
below 25 %. Otherwise it is **non-selective** and the association is closed as
an evidential route. The exclusive variant, if it passes in 0 reallocations,
is closed outright.

## T2 - Line-level hand attribution on one folio

Data: all ZL text lines with at least 4 cleaned tokens from pages carrying a
$H hand label (1-5); page hand = $H.

Per-line features (13): character-bigram conditional entropy h2, mean word
length, TTR, and the fractions of tokens ending in each of the 10 most frequent
2-character suffixes of the pooled corpus. z-scored on the training data.

- **T2-A (does a line carry its hand?)** Leave-one-page-out nearest-neighbour
  among lines of other pages; same-hand rate compared with a page-level
  permutation null of $H (500 permutations), overall and restricted to pairs
  of pages in the same Currier language. Signal exists only if the observed
  rate exceeds the null 95th percentile AND chance by at least 10 points.
- **T2-B (one folio)** Pre-chosen folio: f72r (panels f72r1-3, all $H=4, the
  largest circular-text folio). Statistic: fraction of its lines whose nearest
  neighbour (other pages, same locus kind where possible) belongs to a page of
  another hand. Compare with the same statistic for every other $H=4 page.
  Heterogeneity is flagged only if f72r exceeds the 95th percentile of that
  distribution.
- **T2-C (power)** If T2-A fails, no text-based line attribution is possible at
  this sample size and the "separate graphical verification" is declared to
  require image-based palaeography, not transcription text. If T2-A passes,
  the same classifier is applied to f72r and the minimal detectable injected
  fraction of foreign-hand lines (q = 0.1 to 0.5) is estimated by simulation.

No threshold will be changed after seeing results. Negatives are deliverables.
