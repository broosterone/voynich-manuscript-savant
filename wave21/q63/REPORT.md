# Q63 - Joint segmentation of signs, spaces, abbreviations and phonetic units

Workstream Q63, wave 21, Voynich assault, 2026-12-17. Folder: `wave21/q63/`
Pre-registration: `PRE-REGISTRATION.md` (written before any statistic below was computed).
No word is assigned a meaning. All source files were read only.

## Abstract (French)

**Resume.** La question Q63 du depot `alxbouchard/voynich-research` demande une segmentation
conjointe des signes, des espaces, des abreviations et des unites phonetiques ; les variantes BPE des
phases precedentes ne resolvent pas ce probleme complet. Nous avons preregistre cinq experiences sur
les corpus partages (ZL3b, IT2a) et des temoins latins et italiens. Les espaces forment la couche la
mieux determinee : ils se recuperent mieux que dans les langues naturelles avec le lexique propre du
corpus (F1 0,78 contre 0,65 a 10 000 jetons) et leur signature de transition correspond a celle d'une
frontiere linguistique. Les signes ne sont pas retrouves par BPE (F1 maximal 0,71 pour les espaces,
55 % des occurrences egales a un glyphe standard a l'echelle du repertoire). L'atomicite des codes
multi-caracteres n'est pas identifiable par les statistiques de coupure : le critere n'a pas plus de
pouvoir qu'un temoin apparie. Aucun caractere EVA ne se comporte comme un composant deterministe,
contrairement au `q` latin toujours suivi de `u`. Les unites phonetiques ne peuvent pas etre
determinees a partir du texte seul, faute d'ancrage externe. Conclusion : Q63 ne peut pas etre close
par le texte seul ; ce qui manque est un ancrage externe (glose datable, passage connu, paleographie
independante) ou un modele generatif conjoint a pouvoir predictif hors echantillon.

## Question and prior state

Codex repo, `docs/PISTES.md` (Autres pistes): *"Segmentation conjointe des signes,
espaces, abreviations et unites phonetiques. Les BPE et variantes des phases precedentes ne
resolvent pas ce probleme complet."*

Prior Codex work read for this report (cached tree under `wave9/q1-open-questions/data/repo/`):
`docs/PISTES.md`, `docs/BILAN.md`, `research/2026-12-14-autour-des-tiges` (BPE structural probe,
Tauber data), `research/2026-12-14-alphabet-de-ligne/BILAN_FINAL.md`,
`research/2026-12-13-autres-decoupages` (composite-sign family excluded; whole-word and three-piece
underpowered), `research/2026-12-12-unites-de-lecture` (fixed-table bound: at most 113 distinct
outputs for 826 forms), `research/2026-12-14-nuls-et-abreviations` (null signs and two-letter
abbreviations excluded with powerful tests), `research/2026-12-15-lettres-abregees`.
Our earlier waves: `wave1/b1-corpus` (transcription disagreement: 52.5% of token-count-differing
lines are pure segmentation) and `wave7/g2-suffix-grammar` (suffix classes).

## Data

- `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-), `IT2a-n.txt` (EVA-T), parsed with the wave1 IVTFF parser
  (copied to `src/ivtff.py`). GC2a (v101) was inspected for the separator inventory only: its
  alphabet is not interchangeable with EVA, so it cannot serve as a character-level witness.
- Control token lists from `wave3/c4-battery/data/corpora_full.json` (LATIN = Caesar, ITALIAN =
  Manzoni, ZL, IT, SHUF_V), flattened to token sequences.

## E1 - Witness segmentation atlas (ZL vs IT)

Method: lines paired on exact (page, line number); characters aligned with difflib (`?` run rule of
b1); each ZL separator mapped through the alignment. 5,214 paired lines.

| quantity | value |
|---|---|
| ZL space boundaries (paired lines) | 33,247 |
| IT space boundaries | 32,704 |
| confirmed (boundary in both witnesses) | 31,060 = **93.4%** of ZL |
| contested (exactly one witness) | 1,084 = **3.3%** |
| unmappable through alignment | 1,103 = 3.3% |
| IT-only boundaries | 1,644 = 5.0% of IT |
| boundary confirmed but strength class differs | 2,191 = 7.1% of confirmed |
| lines with identical characters | 3,182 |
| ... of which different boundary sets | **703 = 22.1%** |
| per-page contested rate | median 3.3%, max 12.1% (225 pages) |

Separator inventory: ZL uses `.` 30,562, `,` 2,331, `<->` 742, `<~>` 6; IT uses `.` 31,849 and
`<->` 855 - **no uncertain-space comma at all**. The 2,036 `uncertain|confident` cases are therefore a
property of ZL's transcription practice, not an inter-witness observable.

*Pre-registered expectation:* contested >= 10%. **Refuted** (3.3%). Even counting unmappable
positions (3.3%), the explicit disagreement stays near 6-7%; the real ambiguity is the strength
layer (7.1%) and the 22.1% of character-identical lines that are still segmented differently.

## E2 - Space recovery from a corpus's own unigram word lexicon

Method: first half of the tokens gives a unigram lexicon; the space-free second half is Viterbi-
segmented (semi-Markov model, OOV spans scored by a character unigram with a geometric length
prior); boundary F1 against the true spaces.

| corpus | N | F1 | shuffled-boundary F1 | oracle-lexicon F1 |
|---|---|---|---|---|
| ZL | 10,000 | **0.776** | 0.234 | 0.961 |
| IT | 10,000 | **0.752** | 0.238 | 0.964 |
| LATIN | 10,000 | 0.652 | 0.218 | 0.997 |
| ITALIAN | 10,000 | 0.646 (5 random subsamples 0.690-0.709) | 0.275 | 0.985 |
| ZL | 20,000 | 0.831 | 0.217 | 0.957 |
| IT | 20,000 | 0.816 | 0.221 | 0.963 |
| LATIN | 20,000 | 0.677 | 0.212 | 0.997 |
| ITALIAN | 20,000 | 0.673 | 0.269 | 0.986 |

Digraph variant (EVA `ch`, `sh`, `ee` merged into single signs): ZL 0.782, IT 0.768.

*Decision rule:* "recoverable" if F1_VMS >= min(F1_LATIN, F1_ITALIAN) - 0.10. **Passed**: the VMS space
layer is recovered at least as well as Latin and Italian at matched token counts. Caveat: Voynich
tokens are shorter and far more repetitive than prose words, so part of the advantage reflects
lower per-token entropy; the comparison is matched in token count, not in entropy.

## E3 - BPE against signs and spaces

Method: byte-pair encoding on the space-free character stream (10,000 tokens per corpus), merge
grid V in {25..800}; boundary F1 against the true spaces.

| V | ZL | IT | LATIN | ITALIAN |
|---|---|---|---|---|
| 25 | 0.538 | 0.535 | 0.343 | 0.366 |
| 100 | 0.634 | 0.652 | 0.407 | 0.316 |
| 400 | 0.699 | 0.721 | 0.493 | 0.302 |
| 800 | **0.707** | **0.728** | 0.547 | 0.306 |

No corpus reaches F1 0.80 in the grid (pre-registered "BPE solves spaces" rule: **not satisfied**).
The VMS is where BPE works best, yet the gain per doubling is shrinking (+0.008 from 400 to 800 for
ZL), and by V = 800 the inventory has 825 token types - far beyond any plausible sign inventory.

Sign alignment (ZL): at V* = 25 (50 token types against 25 EVA character types), only **55.2%** of
token occurrences equal a standard EVA glyph. The top tokens mix glyphs (`y`, `o`, `d`, `sh`, `ch`, `k`) with
non-glyph sequences (`dy`, `ol`, `che`, `ok`, `or`, `daiin`): BPE merges frequent sequences, not signs.

Witness stability: BPE applied to a word type is deterministic, so type-level agreement between
witnesses is 100% by construction (2,566 shared types); witness differences can only come from
different type inventories, not from the subword layer.

## E4 - Abbreviation atomicity

Method: for every character bigram with >= 50 inside-token occurrences in ZL, count inside
occurrences and splits (x at token end, y at next token start). 116 candidates; 20 never split in
either witness (including `ch`, but also `in`, `qo`, `ii`, `kh`, `am`, `ir`, ...`).

Control: bigram-frequency-matched random pairs drawn from the observed inside-bigram distribution.
**Zero-split rate: observed 17.2%, control 18.6%.** The split criterion therefore has no power to
identify glyph units - never splitting is what frequent bigrams do by chance at this boundary rate.
The atomic list is not evidence.

### E4b - Character determinism (better-powered follow-up)

Calibration: in Latin and Italian, `q` is deterministic (always followed by `u`, H = 0) - the
method detects a genuine dependency in known languages. In the VMS: **no EVA character is
deterministic**. The most constrained is `q` (H(next) = 0.23 in ZL, 0.22 in IT), then `c` (0.97) and
`s` (1.31-1.42). Multi-character codes such as `ch` are not separable from free sequences by these
statistics, and no character behaves as a pure component of a larger unit.

## E5 - Boundary signature: within-word vs across-space transitions

Method: conditional entropy H(next | prev) over 10,000 sampled bigram events of each kind, 200
bootstrap resamples.

| corpus | H within | H across | difference [95% CI] |
|---|---|---|---|
| ZL | 2.063 | 2.994 | **+0.931 [0.887, 0.974]** |
| IT | 2.084 | 3.044 | +0.960 [0.929, 0.999] |
| LATIN | 3.107 | 4.007 | +0.901 [0.871, 0.924] |
| ITALIAN | 2.994 | 3.945 | +0.952 [0.919, 0.985] |
| SHUF_V | 2.060 | 3.176 | +1.116 [1.077, 1.149] |
| ZL token shuffle | 2.039 | 3.176 | +1.137 [1.102, 1.172] |

*Pre-registered direction* (H_across > H_within for natural language): **confirmed** for the VMS,
with a magnitude between Latin and Italian and clearly below its own shuffled controls. The space
layer carries a boundary signal consistent with linguistic word edges - a necessary condition,
not proof that the signs are phonetic.

## Verdict by layer

1. **Spaces - best determined.** Witnesses agree on 93.4% of boundaries; the layer is recoverable
   from the corpus's own lexicon better than Latin/Italian; its transition signature matches natural
   language. Residual ambiguity: 3-7% of boundaries plus strength differences, and 22.1% of
   character-identical lines segmented differently.
2. **Signs - conventional, not derivable.** EVA's inventory is a transcription convention. BPE at
   the sign scale recovers only 55% standard glyphs, and no character is deterministic (E4b), so
   statistics cannot decide which multi-character codes are single signs.
3. **Abbreviations - not identifiable from text.** Split statistics have no power (E4), no
   deterministic components exist (E4b), and the Codex null-sign / two-letter tests already excluded
   some families. A brevigraph inventory needs palaeographic or external evidence.
4. **Phonetic units - not testable from text alone.** No sign-sound correspondence can be verified
   without an external anchor; E5 only shows the space layer is compatible with linguistic
   boundaries.

## What is missing, and why no further progress from text alone

The text constrains "word-like units" well, but below them (signs) and above them (abbreviations,
sounds) the same string statistics are compatible with a large equivalence class of segmentations.
Closing Q63 needs one of:

- an **external anchor**: a datable aligned gloss, a passage whose content is known, independent
  palaeography of discriminating loci (Q65), or a reader that recovers hidden keys and abstains on
  adversarial witnesses - the Codex repo's own restart conditions;
- a **joint generative model** of inventory, segmentation, abbreviation expansion and sound mapping
  with out-of-sample predictive power, calibrated against no-message generators under one budget
  (Q67, Q69).

Until then, Q63 stays open with the state above: spaces established as a consistent unit layer;
signs and abbreviations underdetermined; phonetic units untouched. This is a reasoned negative,
not a failure of effort: the experiments were pre-registered, powered where possible, and the
negative results (E3, E4) are reported with their controls.

## Honest negatives and refuted expectations

- E1: the pre-registered expectation "contested >= 10%" was wrong; explicit boundary disagreement
  is 3.3% (6-7% counting unmappable positions). The larger ambiguities are strength classes and the
  22.1% of identical-character lines with different boundaries.
- E3: BPE recovers neither spaces (F1 <= 0.73) nor signs (55% glyph alignment) - the Codex
  statement "BPE variants do not solve the complete problem" is confirmed quantitatively.
- E4: the zero-split atomicity criterion is indistinguishable from a frequency-matched control; it
  cannot identify abbreviation units.
- E2's VMS advantage over Latin/Italian is partly attributable to lower per-token entropy; it is not
  evidence of phonetic words.

## Reproduce

```
cd wave21/q63
python3 src/probe.py            # control corpora structure
python3 src/e1_witness_atlas.py # E1
python3 src/e2_space_recovery.py# E2
python3 src/e3_bpe.py           # E3
python3 src/e4_abbrev_atomicity.py # E4
python3 src/e4b_determinism.py  # E4b
python3 src/e5_boundary_entropy.py # E5
```

Outputs in `data/`: e1_witness_atlas.json, e2_space_recovery.json, e3_bpe.json,
e4_abbrev_atomicity.json, e4b_determinism.json, e5_boundary_entropy.json.
