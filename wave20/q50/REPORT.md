# Q50 - A third admissible occurrence of `okchdy`

Workstream Q50, wave20. Date: 2026-12-17. Folder: `wave20/q50/`.
Status: **BLOCKED - the question cannot be closed from text; no third
admissible occurrence exists.**

## Abstract (French)

**Question.** Une troisieme occurrence admissible du groupe `okchdy`
est necessaire pour une prediction independante (Codex,
`docs/PISTES.md`, « Dessins et inscriptions »). **Donnees.**
ZL3b-n.txt (EVA) et IT2a-n.txt (EVA-T), plus les fichiers de l'etude
VOISINAGE du depot Codex (60 fenetres masquees, positions et
cotations). **Methode.** Pre-enregistrement : recensement exhaustif
des occurrences exactes, grille d'admissibilite reprise du plan source
(meme groupe, etiquette simple Ln/Lt, lectures concordantes, position
verifiee), puis calcul du taux de base du motif conduit+ouverture chez
les 60 temoins. **Resultats.** Sur 27 lieux contenant `okchdy` (union
ZL/IT), seuls f78r.2 et f83v.34 sont des etiquettes simples Ln/Lt
concordantes - les deux cas connus. Les deux autres occurrences en
etiquette sont sur le depliant des rosettes (`fRos.90`, `fRos.125`),
type L0, absentes de IT, sans position verifiee. Le motif C+J est
present dans 22 des 60 fenetres (p = 0,367) : meme une troisieme
fenetre favorable ne donnerait rien (P = 0,37), il en faudrait 5 pour
atteindre le seuil 0,0125 du plan source. **Limites.** Texte seul, deux
temoins de meme histoire editoriale, pas d'image ici. **Prochain test.**
Localiser les etiquettes des rosettes sur le scan pour verifier si
elles longent un conduit, ou changer de famille temoin.

## Question and source

Q50 of the Codex repo open-questions map, from `docs/PISTES.md`,
bullet "Dessins et inscriptions" (fetched copy: `src/PISTES.md`,
line 119):

> Soixante fenetres cotees par deux lecteurs IA avec les mots masques.
> Les deux cas de `okchdy` partagent une ouverture avec vingt autres
> fenetres. Aucune troisieme occurrence admissible du meme groupe dans
> cet ensemble.

The supporting plan (`VOISINAGE_PLAN.md`) defines the selection:
*"Les 60 inscriptions Ln et Lt simples a lectures concordantes et aux
positions deja controlees dans les bains"* and states: *"Les deux
occurrences initiales de okchdy ne laissent aucun exemple neuf du
meme groupe dans les 60."* The pair report
(`gestes-des-bains/gestes/paire/RAPPORT.md`) adds the family
`o·X·ch·d·y`: four concordant L* occurrences (f77r.49 `otchdy`,
f78r.2 `okchdy`, f80r.2 `olchdy`, f83v.34 `okchdy`), all inside the
same 60 windows, and no new concordant figure for its prediction.

The task here is to look outside the 60 windows for a third
*admissible* occurrence that would give an independent prediction.

## Data

| File | Content | Use |
|---|---|---|
| `tmp/voynich-2026-12-16/ZL3b-n.txt` | EVA, Zandbergen-Landini v3b | primary |
| `tmp/voynich-2026-12-16/IT2a-n.txt` | EVA-T, Takahashi 2a | second witness |
| `data/codex/key.csv` | the 60 window loci, viewer positions | admissibility A4 |
| `data/codex/features.csv` | per-window consensus ratings H,C,J,B,E,R | base rate C2 |
| `data/codex/repeats.csv`, `agreement.csv` | repeated words, reader agreement | context |
| `src/PISTES.md`, `src/VOISINAGE.md`, `src/VOISINAGE_PLAN.md`, `src/RAPPORT.md`, `src/COMPARAISON.md` | Codex sources | question definition |

GC2a (v101) is excluded: its alphabet is not EVA-comparable at glyph
level, so `okchdy` cannot be identified there. No image was used in
the confirmatory part.

## Method

Full design in `PRE-REGISTRATION.md`, written before the confirmatory
statistics. Summary:

- **Occurrence**: token exactly `okchdy` after IVTFF cleaning.
- **Admissible** (all four, from `VOISINAGE_PLAN.md`): A1 exact token;
  A2 simple `Ln`/`Lt` label (single-token locus); A3 concordant ZL and
  IT reading at the same page.locus; A4 verified scan position.
- **Decision rule**: Q50 is closed-positive only if a third occurrence
  satisfies A1-A4; otherwise closed-negative (blocked) with the exact
  missing criteria documented.
- **C1** admissibility census (`src/admissibility.py`). **C2** base
  rate of the C&J motif among the 60 windows and the number k of
  further windows needed for the source study's per-feature alpha
  0.0125 (`src/base_rate.py`). **D1-D3** descriptive inventories
  (`src/descriptives.py`).

Reproduce from this folder:

```sh
python3 src/enumerate_okchdy.py
python3 src/admissibility.py
python3 src/base_rate.py
python3 src/descriptives.py
```

## Results

### C1 - admissibility census (decision: blocked)

Exact `okchdy` occurrences: 27 tokens at 26 loci in ZL, 20 tokens at
20 loci in IT, union 27 loci (7 ZL-only loci, 1 IT-only, 19 shared).

| Criterion | ZL | IT |
|---|---|---|
| exact `okchdy` tokens | 27 | 20 |
| ... in L-type loci | 4 | 2 |
| ... satisfying A2 (simple Ln/Lt) | 2 | 2 |
| ... satisfying A1-A4 (admissible) | **2** | **2** |

The admissible occurrences are exactly the two known windows:
**f78r.2** (`@Lt`, position 1841,360) and **f83v.34** (`@Ln`, position
2252,2062). Every other locus fails at least one criterion:

- 25 loci are not simple Ln/Lt labels (A2): 23 are running paragraph
  text (`P0`/`Pb`/`P1`), circular (`Cc`) or radial (`Ri`/`Pr`) loci and
  2 are Rosette `L0` labels.
- 2 additional Rosette loci carry `okchdy` as a label but are `L0`,
  two-word at fRos.90 (`okchdy kary`) and ZL-only: A2, A3 and A4 all
  fail. The four label occurrences in ZL are:

| Locus | Type | Text | IT | Position |
|---|---|---|---|---|
| f78r.2 | Lt | okchdy | okchdy | yes (1841,360) |
| f83v.34 | Ln | okchdy | okchdy | yes (2252,2062) |
| fRos.90 | L0 | okchdy kary | absent (no fRos page in IT) | no |
| fRos.125 | L0 | okchdy | absent | no |
- The closest near-miss in the baths is **f84v.46** (`@Pb`,
single token `okchdy`, concordant in ZL and IT), but it is paragraph
type (A2 fails) and has no verified position (A4 fails).
- 8 loci fail A3 (7 ZL-only, 1 IT-only: f73v.22).

No occurrence passes A2 outside the two known ones: in the entire
manuscript, `okchdy` never appears in another `Ln` or `Lt` label.

### C2 - base rate of conduit+opening (C&J) among the 60 windows

Consensus columns of `features.csv` (1 = both masked readers present):
C in 25/60 windows, J in 22/60, C&J in **22/60**. Base rate
p_CJ = 0.367. Probability that k further windows all show C&J
(without replacement):

| k | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| P(k) | 0.367 | 0.131 | 0.0450 | 0.0150 | **0.00482** | 0.00149 |

The minimal k reaching the source's per-feature alpha 0.0125 is
**k = 5**. A single third admissible occurrence - the object Q50 asks
for - would bring P = 0.37, i.e. no evidence at all. The two known
windows show H,C,J,B,E,R = 0,1,1,0,1,0 (f78r.2) and 1,1,1,1,1,0
(f83v.34); they are 2 of the 22 windows carrying C&J.

### D1-D2 - near variants and family

- Label tokens with the `okchd` stem (ZL): f78r.1 `okchdldlo`,
f78r.2 `okchdy`, f83v.34 `okchdy`, fRos.11 `okchdarar`, fRos.90
`okchdy`, fRos.125 `okchdy` (IT: only the three f78r/f83v ones).
- Family `o·X·ch·d·y` in L*: ZL 13 tokens, IT 4. The four IT-concordant
family occurrences are f77r.49 `otchdy`, f78r.2 `okchdy`, f80r.2
`olchdy`, f83v.34 `okchdy` - all four inside the 60 windows. The
nine ZL-only ones are 7 Rosette `L0` labels plus f67v2.1 and
f68r1.23. At family width as well, nothing concordant exists outside
the 60 windows.

### D3 - exploratory label share of `okchdy`

In ZL (37,799 tokens, 758 in L loci, p = 0.0201): `okchdy` occurs 27
times, 4 in L loci. Binomial tail P(X>=4) = 0.00196, and the share
4/27 ranks at the 98.7th percentile of the 77 frequency-matched word
types (22-33 occurrences). Under the pre-registered exploratory rule
this looks label-enriched. **Sensitivity:** without the Rosette page
(21 occurrences, 2 labels, p_L = 0.0162) the binomial tail is 0.0447,
not significant. The apparent enrichment is carried by the two
Rosette `L0` labels; it is fragile and no Q50 claim rests on it.

## Answer to Q50

**What is missing.** A third occurrence of `okchdy` (or of the family
`o·X·ch·d·y`) that is simultaneously: a real label next to a drawing,
read the same way by a second transcription, localized on the scan, and
in a drawing register where "conduit / opening" has a defined
counterfactual. The manuscript contains none. The only extra label
occurrences are two `L0` labels of the Rosette foldout, which fail the
type criterion, have no IT counterpart (IT omits the whole page) and no
verified position.

**What we established instead.** (1) The complete inventory: `okchdy`
is mostly running-text vocabulary (23 of 27 ZL tokens are outside L
loci); exactly two occurrences are simple Ln/Lt labels, and they are
the two known windows. (2) The family `o·X·ch·d·y` has exactly four
concordant L* occurrences, all inside the 60 windows. (3) The
quantitative size of the evidence gap: C&J is present in 22/60 bath
windows (p = 0.367), so even one new favourable window would be
worthless; five would be needed for the source's per-feature alpha.

**Why no further progress is possible from text alone.** The
prediction concerns what is drawn next to the label; text can only
supply occurrences, and the occurrence census is now complete and
negative at every family width. No additional text statistic can
manufacture a specimen. Getting past the block needs image positions
for the Rosette labels (their position source is not registered to the
Yale scan in the data available here), a second transcription of the
foldout, and a matched control within the same panel - none of which
is a text-only step.

## Limitations

- ZL and IT share editorial history; IT lacks the Rosette page
entirely, so A3 can never pass there.
- The 60-window ratings come from two AI readers, not human experts
(agreement table in `agreement.csv`); windows with `?` were treated
as not present in C2.
- "Admissible" is the source plan's definition; a different study
could relax it, but relaxing type or register changes the question.
- Exact-token matching ignores weak-space joins; the family analysis
(D2) covers part of that, and no joined `okchdy` occurs in L* lines.
- No image was inspected; positions quoted are the source's viewer
  coordinates. Placa's positioned Rosette transliteration (CC BY 4.0)
  does cover `fRos` tokens, but its folio frame (2412 x 2375) is a
  Beinecke scan crop not registered to the Yale IIIF image available
  here, so it cannot verify A4 either; the Codex otoldy study needed
  it to locate fRos.45 in the first place.

## Next test

If the block is to be attacked, it should not be by looking for more
`okchdy`: (1) register the Placa folio frame to the Yale IIIF scan,
localize the two Rosette `L0` labels, and compare their neighbourhoods
with a matched set of other Rosette labels - descriptive only, since
the IT concordance (A3) can never be satisfied for a page IT omits; or
(2) switch to a label family with enough specimens for a within-panel
design (`otedy` has four L* occurrences in the 60 windows but
inconsistent motifs). Both require images, not text.

## Files

- `PRE-REGISTRATION.md` - fixed definitions, decision rule, statistics
- `src/ivtff.py` - IVTFF parser (ZL/IT, fRos page name)
- `src/enumerate_okchdy.py` - C0 inventory (`data/okchdy_occurrences.csv`, `data/okchdy_summary.json`)
- `src/admissibility.py` - C1 census (`data/admissibility.csv`, `data/admissibility_summary.json`)
- `src/base_rate.py` - C2 base rate (`data/base_rate.json`)
- `src/descriptives.py` - D1-D3 (`data/descriptives_q50.json`)
- `data/codex/`, `src/*.md` - read-only copies of the Codex sources
