# Q13 - Contact indices between leaves: pre-registration

Written 2026-12-16, before any measurement in this folder. No result below was computed first.

## Question (verbatim source)

`docs/PISTES.md` (Après l'étude 150), alxbouchard/voynich-research:
"S150: the eight matches that distinguish two page orders need contact indices between leaves;
can known contact marks be recovered on other quires first?"

Study 150 (`research/2026-12-15-les-deux-moities/`) lists the eight between-sheet openings that
distinguish Layfield-Davis Table 14 (77 78 75 76 79) from Table 15 (76 77 79 75 78), and its
PROTOCOLE states: "Les dépôts de pigment en miroir demandent un contrôle photo différent. Ils ne
sont pas testés dans ce dossier. Toute procédure de recherche automatique de ces marques devra
d'abord reconnaître des cas documentés sur d'autres feuilles."

## Definitions fixed in advance

- A **contact mark** is a pigment deposit or ink offset on a leaf surface attributable to physical
  contact with another leaf.
- **Class A**: the two halves of one folded sheet (conjugate faces). They touch whenever the sheet
  is closed. A class-A mark carries no information on the stacking order of sheets.
- **Class B**: facing surfaces of two different leaves (adjacent in a stack). Only class B
  constrains the order of sheets.
- **Class C**: non-facing surfaces of different leaves, possible only under unusual pressing or
  rebinding.

## Inventory of documented marks (from the literature, before any measurement)

- **K1** f33v-f40r pigment continuation across the fold (class A). Sources: BOTANIQUE.md
  (2026-12-14-manuscrits-apparentes), Layfield & Davis paras 7-10, Pelling.
- **K2** blue paint transfers onto "opposite pages" (class B). Source: Zandbergen,
  voynich.nu/extra/sp_origin.html: transfers "mainly of the dark blue paint ... consistent with the
  present binding", only looked at "in piecemeal fashion", most actively by Pelling.
- **K3** red paint contact transfer f78v-f81r (class A, conjugate faces of one sheet). Source:
  Pelling, ciphermysteries.com voynich-codicology.
- **K4** greyish traces on facing pages of quire 13 (class B, coordinates unpublished). Source:
  study 150 RAPPORT.
- **K5** ink mark shared between 24v and 23v at the block edge, recovered geometrically in study
  149 (3.61 px error, 5/5 same-detail calibration controls). It dates to the quire-numbering
  episode, not to any reading order.

## Test P1 (computable now from the standard Yale IIIF scans)

Can the documented K1 pigment continuation be recovered automatically at the fold?

Data: Yale IIIF f33v image 1006139, right-edge strip x in [2221, 2871]; f40r image 1006152,
left-edge strip x in [0, 650]. Both full height.

Procedure (fixed):
1. Grayscale-free colour analysis in HSV after vertical rescaling of both strips to height 940.
2. A = f33v strip flipped horizontally (u = distance from the fold, increasing rightward);
   B = f40r strip as-is (u = distance from the fold). A(u) should match B(u - h) for an unknown
   hidden margin h.
3. Colour mask: S >= 60 and V >= 40 (8-bit scales). Blue mask: H in [140, 200] with S >= 60.
   Masks are binary and dilated with a 2-px square.
4. Score(A,B) = max over dy in [-30,30], dx in [-30,30] (pixels at height 940, step 1) of the cosine
   overlap |A & shift(B)| / sqrt(|A| |B|).
5. Decoy set: all 7 verso right strips (33v..39v) x 7 recto left strips (34r..40r) of quire 5 = 49
   pairs, same procedure. The four fold pairs of quire 5 (33v-40r, 34v-39r, 35v-38r, 36v-37r) are
   conjugates; only 33v-40r is documented as carrying pigment across the fold.

Pre-registered success criteria:
- S1a: (33v, 40r) ranks in the top 3 of 49 by the colour-mask score.
- S1b: (33v, 40r) ranks in the top 3 of 49 by the blue-mask score.
- S1c: its colour-mask score exceeds 95% of its own scores under 200 random circular shifts of B
  along y (seed 20261216).
Failure on any criterion is reported as a negative, with the observed rank.

Pre-declared interpretation limit: P1 validates class-A pigment continuity only. It does **not**
validate class-B mirror-deposit recovery, which is what Q13 needs for the eight contacts.

Test P2 (a known class-B deposit) is **not runnable** with the material in this workspace: no
published coordinates exist for K2 or K4, and K3 is class A. It is documented in REPORT.md with
the exact image data that would be required.

## Analysis P3 (model-based decision power, no manuscript data)

Given a deposit detector with sensitivity q on true contacts and false-positive rate p per examined
verso-recto pair, what recovery quality is needed before the eight contacts can decide the order?

Model (verified against study 150 contacts.csv and orders.csv): a sequential order of the five
sheets gives 9 openings = 5 invariant conjugate openings + 4 variable between-sheet openings out
of 20 possible directed pairs. Each variable pair is an opening in 24 of the 120 orders.
Decision by maximum likelihood with known (q, p) over the 120 orders.

Grid: q in {0.2, 0.3, ..., 1.0}, p in {0, 0.005, 0.01, 0.02, 0.05, 0.1}. Monte Carlo, 20,000 runs
per cell, seed 20261216. Reported:
- P(correct order) for each cell;
- P(Table 15 chosen | Table 14 true) for each cell;
- the smallest q at p = 0.01 reaching P(correct) >= 0.95.

Success is a reported table, not a threshold: it constrains what P1/P2 must achieve.
