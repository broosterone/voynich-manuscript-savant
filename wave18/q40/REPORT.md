# Q40 - Marks on the lines and reserved elements

Workstream Q40, wave 18, Voynich assault, 2026-12-17. Folder `wave18/q40/`.
Pre-registration: `PRE-REGISTRATION.md`, written before any new statistic of
this workstream was computed. No word is assigned a meaning anywhere in this
work.

## Résumé (français)

**Question.** Q40 (S122, `docs/PISTES.md`) : toute autre proposition de marque
doit montrer sa trace sur les lignes et restituer des éléments réservés ; la
seule ressemblance des fréquences ne suffit pas.
**Trace sur les lignes.** Le mécanisme de l'étude 122 (une marque fixe tous les
huit mots) impose que toute fenêtre de 8 groupes consécutifs contienne une
marque. Sur ZL et IT, aucun signe ne le fait : le meilleur (`y`) laisse 297 et
289 fenêtres à couvrir par des marques supplémentaires. Sa couverture (96 %)
n'est pas meilleure que celle d'un placement au hasard à même fréquence
(p = 0,989).
**Éléments réservés.** Un signe-marque ne commence jamais un mot. ZL n'offre que
3 signes admissibles (`b h u`), IT aucun ; la meilleure famille explique 0,12 %
des signes intérieurs de ZL [0,10-0,14 %], contre 27 % dans un contrôle planté
et 25,6-40,2 % dans les simulations de l'étude 122.
**Fréquences seules.** Un leurre qui conserve exactement la distribution des
finales et des longueurs détruit la trace (E passe de 0 à 1 380 sur le contrôle
marqué) et l'information mutuelle intra-ligne (0,18 -> 0,007 bit).
**Verdict.** Q40 est fermée négativement pour le mécanisme littéral ; les
variantes restantes (marque confondue avec une unité ordinaire, règle
dépendante du contexte) ne sont pas décidables à partir du texte seul.

## Question and source

Q40 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`alxbouchard/voynich-research`, `docs/PISTES.md` (after study 122):

> S122: any other proposed mark must show its trace on the lines and restore
> reserved elements; frequency resemblance alone is not enough.

Repository state `open`; our map status `partial` (wave2/e1-bounds,
wave7/g3-positional-null: reserved permutations and positional nulls used, on
our own statistics). Source material read (read-only copies in `src/`):
S121 `RAPPORT.md` + `PROTOCOLE.md`, S122 `RAPPORT.md`, `PROTOCOLE.md`,
`RECOPIE.md`, `BILAN.md`, `ETALON.md`, `ORDRE.md`, and `docs/PISTES.md`.

The sentence is a criterion on proposed marks, not a single yes/no claim. It is
split into three executable clauses:

1. **trace on the lines**: the recopy-surviving consequence of the round-15
   mechanism (Knapp & Zora, reproduced in S122) - a fixed mark appended to the
   eighth word of each 8-word row means every window of 8 consecutive whole
   groups contains a marked group;
2. **reserved elements**: the marks are signs reserved for that use (never
   ordinary letters, never word-initial), at most 4 marks and 9 bases, one mark
   per base, no two adjacent;
3. **frequency resemblance alone is not enough**: matching aggregate
   statistics must not count as evidence for a mark.

## Prior evidence in our waves (reused, not recomputed)

- **E1 (wave2/e1-bounds)**: within-line word-boundary MI in ZL is 0.1800 bits
  (S_dep), 42x the Naibbe cipher and 33x a Timm-style generator; edge-glyph
  coupling does not separate the corpora.
- **G3 (wave7/g3-positional-null)**: position classes alone generate ~0
  within-line MI (POS -0.0030 bits vs observed 0.1728 at 20k words), so the
  dependence is a genuine sequential property, not a line-position artefact.

A line-end mark mechanism is a positional mechanism. G3 already shows that
position effects do not carry the manuscript's dependence; the tests below ask
whether any periodic mark is present at all.

## Data and preparation

ZL (`ZL3b-n.txt`, EVA-) primary, IT (`IT2a-n.txt`, EVA-T) replication;
GC2a not analysed (non-EVA alphabet, same exclusion as E1). Latin prose
(Gutenberg #218, copied read-only) serves as the control language.

Tokens: IVTFF parser (read-only copy of `wave2/b6-line-grammar/src/ivtff.py`),
apostrophes removed, kept if `^[a-z]+$`; unreadable/uncertain tokens dropped
and recorded as FREE positions. Glyphs: greedy EVA longest match
(`cth ckh cph cfh ch sh`). Prose only (P0), segments never crossing a page, a
paragraph boundary or a drawing interruption.

| corpus | segments | tokens | rows | FREE positions |
|---|---:|---:|---:|---:|
| ZL | 2,153 | 33,976 | 5,287 | 202 |
| IT | 2,220 | 33,455 | 5,343 | 72 |
| LATIN | 2,152 | 20,547 | 2,152 | 0 |

## T1 - trace on the lines

Statistic: for each candidate sign `m`, `cov(m)` = fraction of 8-group windows
containing a group that ends with `m` (LTR; starts with `m` for RTL) and
`E(m)` = minimum number of extra mark positions needed to cover every window
(exact for interval stabbing). The mechanism is compatible iff `min_m E(m) = 0`.

**T1a (primary, concatenated segments; the version that survives recopying).**

| corpus | dir | best sign | E | cov | windows |
|---|---|---|---:|---:|---:|
| ZL | LTR | `y` | **297** | 0.9622 | 24,408 |
| IT | LTR | `y` | **289** | 0.9618 | 23,672 |
| ZL | RTL | `o` | **1,144** | 0.7999 | 24,408 |
| IT | RTL | `o` | **1,124** | 0.7975 | 23,672 |

**T1b (strict RECOPIE convention: windows entirely inside one visible row).**

| corpus | dir | best sign | E | cov | windows |
|---|---|---|---:|---:|---:|
| ZL | LTR | `y` | 109 | 0.9702 | 7,626 |
| IT | LTR | `y` | 102 | 0.9711 | 7,069 |
| ZL | RTL | `o` | 588 | 0.8193 | 7,626 |
| IT | RTL | `o` | 555 | 0.8222 | 7,069 |

Per Currier language (T1a, LTR): ZL-A `y` E=165 (cov 0.9180, 6,722 windows),
ZL-B `y` E=131 (0.9792, 17,491), IT-A `y` E=149, IT-B `y` E=139. Treating
FREE positions as excluded rather than as free does not change any value
materially (ZL `y` E=297, cov 0.9607; IT `y` E=289, cov 0.9613).

**H1 (min E > 0) is confirmed** in both transcriptions, both directions and
both conventions.

### Controls and power (pre-registered)

Positive control: Latin prose on ZL's exact segment/row structure, a reserved
synthetic mark `§` planted on every 8th word, 200 replicates per level.

| presence p | best sign = `§` | E(`§`) = 0 | unique E=0 | median E |
|---|---:|---:|---:|---:|
| 1.00 | 1.000 | 1.000 | 1.000 | 0 |
| 0.90 | 1.000 | 0.000 | 0.000 | 361 |
| 0.75 | 1.000 | 0.000 | 0.000 | 896 |
| 0.50 | 0.000 | 0.000 | 0.000 | 1,335 |

The pre-registered 95% identification criterion passes at p = 1 (200/200) and
the detection limit (success < 50%) is p = 0.5. Note that at p = 0.9 the true
sign is still the best one although E = 361: "best sign" alone is a weak
criterion, E = 0 is the strong one.

Ordinary-sign control (mark = the real letter `a`): `a` is the best sign in
1.000 of replicates with E = 0 unique in 1.000 - in Latin no other letter covers
all 8-windows. This does not generalise: a mark that coincides with a frequent
ordinary sign is only identifiable when no other ordinary sign covers the text.

**H4 null (ZL, best sign `y`, 999 within-segment permutations of the final
glyphs).** Observed coverage 0.9622; null mean 0.9664, 97.5th percentile
0.9697; p(above) = 0.989. The observed coverage is *below* random placement.
Secondary (199 permutations): observed min E = 297, null mean 274.6,
p = 0.960. **H4 is confirmed**: there is no line-periodicity signal; the 96%
coverage of `y` is exactly what its frequency produces. For reference
(post-hoc, not a decision input), unmarked Latin on the same structure gives
min E = 1,245 - the manuscript's smaller value comes from `y` being the final
sign of 40% of words.

## T2 - reserved elements

A mark never starts a word, so admissible marks `I0` = signs with zero
word-initial occurrences. Family: at most 4 marks, 9 bases, one mark per base,
no mark as base.

| corpus | I0 (whole corpus) | signs | best family share | 95% CI | control share |
|---|---|---:|---:|---|---:|
| ZL | `b h u` | 3 | **0.122%** | [0.103%, 0.143%] | 25.6-40.2% (S122) |
| IT | (empty) | 0 | 0% | - | 25.6-40.2% (S122) |

Sensitivity with S122's interior-word convention (marks may start only
non-interior words): I0 = `b h n u z` (ZL), `h m n z` (IT); best family share
3.73% (ZL) and 3.87% (IT) - still an order of magnitude below the simulation
controls and below S122's largest manuscript ceiling (14.25% over 80
segmentations).

Positive control: 4 reserved marks on 9 bases planted in Latin (p = 0.5, 50
replicates). The same enumeration recovers the exact mark and base sets uniquely
in **100%** of runs (mean explainable share 27.2%). The procedure is therefore
calibrated; it is easier than S122's control on the 25 real tables, where the
95% identification criterion was *not* reached (70/75 exact maxima).

**H2 is confirmed**: I0 is empty in IT, and the ZL family explains 0.12% of
interior signs, far below 7%.

## T3 - frequency resemblance alone

ZL and decoy D1 (final glyphs permuted within rows, glyph-level):

| corpus | final-glyph distribution | word lengths | h2 (bits) | within-line MI (bits) |
|---|---|---|---:|---:|
| ZL | - | - | 2.2046 | 0.1806 |
| D1 | **TV = 0** (exact) | **TV = 0** (exact) | 2.6252 | 0.0071 |
| D2 (glyphs permuted within words) | TV = 0.639 | TV = 0 (exact) | 3.5518 | 0.0172 |

Cross-check: the ZL within-line MI (0.1806) reproduces E1's S_dep (0.1800) and
is consistent with G3's 0.1728 on a 20k sample.

On the 100%-marked Latin control: the true sign has E = 0, while D1 of the same
text - final-sign frequencies identical by construction (`final_dist_equal_D1 =
true`) - gives best E = 1,380. On ZL, D1 gives E = 310 against 297 observed.
Matching frequencies buys nothing: the same frequency table covers or fails
depending only on placement.

## Answer to Q40

- **Trace on the lines (clause 1): fails for every sign.** No sign is present in
  every 8-window; the best needs 297 (ZL) / 289 (IT) extra marks, and its
  coverage is no better than chance given its frequency. The literal fixed-mark
  mechanism is refuted, and no periodic mark signal is detected.
- **Reserved elements (clause 2): nothing to restore.** The reserved-sign set
  is essentially empty (3 signs in ZL, 0 in IT), and it explains 0.12% of
  interior signs. The mechanism's own rates (25.6-40.2%) are two orders of
  magnitude away.
- **Frequency resemblance alone (clause 3): demonstrated insufficient.** A
  frequency-exact decoy destroys the trace; conversely, a text with the same
  frequencies can pass or fail T1 depending only on placement.

**Verdict: Q40 is closed negatively for the round-15 mark mechanism, and its
remaining variants are not decidable from text alone.** All four pre-registered
hypotheses (H1-H4) are confirmed.

## What is missing, and why no further progress from text alone

- **An explicit alternative mark proposal.** None exists in the repository or
  in our waves: a proposal would have to name the mark sign(s), the base set
  and the rule (when a base carries its mark). Without it, T1/T2 can only be run
  against the simulation's family, which is what this report does.
- **A way to separate a mark from an ordinary letter.** If marks may coincide
  with ordinary units, or be chosen by context, every statistic computed from
  the text alone is also explainable by ordinary spelling variability - S122's
  own protocol states that its criteria eliminate neither case. The identifi-
  cation criterion fails even on the real simulation controls (70/75, below
  95%), so mark identification by maximisation cannot become a key.
- **External evidence.** What would decide is a passage whose content is known
  otherwise (an illustrated or glossed passage), an independent palaeographic
  annotation of the marks, or a prediction made before looking. None of these
  is text-only; no further textual test can replace them.

## Limitations

- The positive control uses ZL's segment lengths and a cycled Latin stream, so
  it calibrates the procedure, not Latin's linguistic independence.
- The ordinary-sign control shows identifiability only in Latin, where no other
  sign covers all windows; it does not bound ambiguity in general.
- T1b follows the RECOPIE convention of never crossing line breaks; T1a is
  stricter about recopying but assumes segment boundaries are meaningful.
- The ZL/IT concordant-line subset requested by S122's ETALON was not built;
  instead both transcriptions were analysed separately and agree on the verdict.
- T2's share is an upper bound under the constraint family; a mark fused with
  an ordinary unit is outside the family by construction.
- The synthetic marks `§ ¶ † ‡` are single characters in a Latin stream, an
  idealisation of the EVA multi-character signs.

## Reproduction

```bash
cd wave18/q40
python3 src/run_t1.py            # T1a/T1b, both directions, per Currier language
python3 src/run_t1_controls.py   # positive/ordinary controls, H4 null, decoys
python3 src/run_t2.py            # reserved-element family + positive control
python3 src/run_t3.py            # aggregate statistics ZL / D1 / D2
```

All runs are seeded (20261216). Data files: `data/t1_manuscript.json`,
`data/t1_controls.json`, `data/t2_results.json`, `data/t3_aggregates.json`.
Source: `src/corpus.py`, `src/t1.py`, `src/t2.py`, `src/run_t1.py`,
`src/run_t1_controls.py`, `src/run_t2.py`, `src/run_t3.py`,
`src/ivtff.py` (read-only copy), plus the read-only Codex documents in
`src/` and `data/latin_pg218.txt`.
