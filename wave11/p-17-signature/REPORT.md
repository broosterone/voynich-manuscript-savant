# P 17-signature - the 17-signature bench of PR #8, applied to ZL, IT and four controls

Workstream P 17-signature, wave 11, Voynich assault, 2026-12-16.
Folder: `wave11/p-17-signature/`. Pre-registration: `PRE-REGISTRATION.md`
(written before the battery was run). No word is assigned a meaning anywhere.

## Résumé (français)

**Question** : le banc à 17 signatures hors-échantillon décrit dans la PR #8
discrimine-t-il réellement le texte du Voynich ? **Source** : PR #8 de
JF10R/voynich-research vers alxbouchard/voynich-research et les métriques de
`exp04`/`exp16` (`evaluate_14_metrics`). **Données** : ZL (EVA-) et IT (EVA-T)
du manuscrit, latin (César), italien (Manzoni), chiffré Naibbe et générateur
d'auto-citation Timm, 11 500 jetons chacun, mis en page ZL. **Méthode** : les
17 sous-métriques sont réimplémentées à l'identique et pré-enregistrées ;
lignes paires pour le vocabulaire, lignes impaires évaluées ; IC à 95 % par
bootstrap de lignes (B = 100). Une signature est « discriminante » si ZL et IT
sortent tous deux de l'intervalle des 4 contrôles du même côté ET si leurs IC
ne recouvrent aucun IC contrôle. **Résultats** : une seule signature est
robustement discriminante, le MI de couture intra-ligne (3) : ZL 0,189,
IT 0,148 contre 0,006-0,064 pour les contrôles. L'entropie conditionnelle (9)
est égalée par Naibbe (2,099 contre 2,113/2,104) ; la répétition immédiate (1)
et l'excès d'édition 1-2 (2) sont dominés par Timm (154,5 et 20,7). ZL ne passe
que 9/17 et IT 12/17 signatures contre l'ensemble des contrôles.
**Limites** : quatre contrôles seulement, signatures corrélées, dépendance à
la mise en page. **Prochain test** : séparer Currier A et B et ajouter d'autres
chiffrés verboses comme contrôle.

## Question

The PR #8 gap: a 17-signature out-of-sample bench was used to compare
generators and ciphers against the Voynich. Which of the 17 signatures
actually discriminate the Voynich text from natural-language and
cipher/generator controls, and where does the Voynich fall on each?

## Source

- PR #8, "Veille : référencer le banc dual ZL/IT, les seuils anti-apophénie et
  les tests de super-unicité" (`https://api.github.com/repos/alxbouchard/voynich-research/pulls/8`).
  Its description cites "17 signatures hors-échantillon (Currier B)" for
  `exp16`-`exp17` (`G9_PseudoLing_HPYP_Automaton`, `G8b_StatefulCipher`).
- The signature set is the 17 sub-metrics returned by `evaluate_14_metrics`
  in JF10R/voynich commit `648004d`, `experiments/exp04_bimodal_scribe_benchmark.py`
  (also used verbatim by exp16).
- EVA helpers (`peel_skeleton`, `split_parts`, `fast_edit_le2`) from
  `src/voynich_lib.py`; `mi_np` from `experiments/exp03_layer_peeling_cryptanalysis.py`.

## Data

Tokenized line lists from `wave3/c4-battery/data/corpora_full.json`
(read-only; built from the shared `ZL3b-n.txt` and `IT2a-n.txt`, the
verified Naibbe ciphertext, the Timm self-citation caricature, Caesar's
Gallic Wars in Latin and Manzoni's Italian novel):

| corpus | role | tokens (full) |
|---|---|---|
| ZL | Voynich target, EVA- | 34,863 |
| IT | Voynich target, EVA-T | 34,411 |
| LATIN | natural-language control | 20,547 |
| ITALIAN | natural-language control | 239,304 |
| NAIBBE | verbose homophonic cipher control | 11,554 |
| TIMM | Timm-style self-citation generator | 38,000 |

Every corpus is cut to **N = 11,500 tokens** (whole lines at a fixed stride;
11,500 is the largest N available to all six) and the odd-indexed lines are
evaluated (about 5,750 tokens) with the even-indexed lines as vocabulary for
signature 14, as in exp04's even/odd page split.

Two layouts are reported:

- **`zl` (primary)**: all corpora rewrapped into the ZL sampled line-length
  sequence (1,358 lines, mean 8.47). ZL keeps its own sampled lines, which
  are exactly this layout. This reproduces the documented bench situation
  (target in its own layout, controls forced into it).
- **`natural`**: each corpus keeps its own line structure (robustness check).

## Method

The 17 signatures are the exact sub-metric definitions of
`evaluate_14_metrics` (see `PRE-REGISTRATION.md` for the list and
`src/vmetrics.py` for the code). Harness adaptations, all pre-registered:

- break = layout line end (the tokenized corpora keep no `<->` markers);
  signature 4a therefore compares the last word of line *j* with the first
  word of line *j+1*;
- `para_end` is unknown, so every line is treated as non-paragraph-final;
- uncertainty: line bootstrap, B = 100, 95% percentile CI;
- order null: each corpus with its words shuffled within each line.

**Decision rule (pre-registered).** A signature is *discriminative* iff
(i) both ZL and IT are strictly outside [min, max] of {LATIN, ITALIAN,
NAIBBE, TIMM} on the same side, and (ii) neither ZL's nor IT's 95% CI
overlaps any control's 95% CI. It is *suggestive* if (i) holds but (ii) does
not. All 17 signatures are reported.

## Validation of the port

Before the cross-corpus battery, the port was checked against the published
`target_ZL` values of exp16 for Currier B odd pages (41 pages, 11,730
tokens, authentic IVTFF breaks and paragraph ends). 13 of 17 signatures match
**exactly** (difference 0.0), including 4a, 4b, 5, 6a, 6b, 8, 9, 10, 11, 12a,
12b, 13, 14. The four shuffle-dependent signatures differ only by Monte
Carlo noise: 3: 0.2419 vs 0.2416; 7: 0.0362 vs 0.0377; 2: 1.49 vs 1.40;
1: 1.358 vs 1.496 (the last two use the internal 6-shuffle null, whose RNG is
not fixed across implementations). `data/validation_exp16_B.json`.

## Results

### 17 signatures, primary layout (`zl`)

| signature | ZL | IT | LATIN | ITALIAN | NAIBBE | TIMM | control range | verdict |
|---|---|---|---|---|---|---|---|---|
| 1_immed_rep_ratio | 3.735 | 2.667 | 0.068 | 0.255 | 0.397 | 154.5 | [0.068, 154.5] | no |
| 2_adj_edit12_excess_pp | 3.97 | 3.43 | -0.52 | -3.56 | -0.29 | 20.68 | [-3.56, 20.68] | no |
| 3_intra_line_seam_bits | 0.1888 | 0.1475 | 0.0317 | 0.0638 | 0.0063 | 0.0097 | [0.0063, 0.0638] | **discriminative** |
| 4a_post_break_q_after_y | 0.1299 | 0.1971 | 0.0 | 0.0 | 0.1746 | 0.0247 | [0.0, 0.1746] | no |
| 4b_pre_break_len_diff | -4.935 | -5.071 | -6.045 | -4.631 | -5.272 | -5.748 | [-6.045, -4.631] | no |
| 5_line_start_dys_rate | 0.4345 | 0.2574 | 0.127 | 0.1844 | 0.2239 | 0.2377 | [0.127, 0.2377] | suggestive |
| 6a_full_line_last_len_diff | -0.366 | -0.05 | -0.173 | 0.172 | -0.005 | 0.2 | [-0.173, 0.2] | no |
| 6b_line_end_m_rate | 0.1612 | 0.0266 | 0.1477 | 0.0016 | 0.0465 | 0.1362 | [0.0016, 0.1477] | no |
| 7_peeled_core_lag1_bits | 0.042 | 0.0317 | 0.0039 | 0.0366 | 0.0057 | 0.0216 | [0.0039, 0.0366] | no |
| 8_mean_word_len | 4.957 | 5.069 | 6.004 | 4.65 | 5.279 | 5.761 | [4.65, 6.004] | no |
| 9_char_cond_entropy_bits | 2.1128 | 2.1037 | 3.291 | 3.1304 | 2.0985 | 3.2369 | [2.0985, 3.291] | no |
| 10_type_token_ratio | 0.3492 | 0.3569 | 0.4295 | 0.3618 | 0.3707 | 0.6536 | [0.3618, 0.6536] | suggestive |
| 11_hapax_type_share | 0.7029 | 0.7027 | 0.691 | 0.7281 | 0.6722 | 0.7343 | [0.6722, 0.7343] | no |
| 12a_hollow_mid_6_20_share | 0.2444 | 0.2226 | 0.2059 | 0.1918 | 0.1219 | 0.083 | [0.083, 0.2059] | suggestive |
| 12b_core_gt20_share | 0.308 | 0.3106 | 0.2132 | 0.344 | 0.3744 | 0.0138 | [0.0138, 0.3744] | no |
| 13_hapax_mid_to_edge_ratio | 0.577 | 0.989 | 1.032 | 0.934 | 1.124 | 0.938 | [0.934, 1.124] | no |
| 14_cross_half_type_exist | 0.3717 | 0.3707 | 0.4025 | 0.3569 | 0.4561 | 0.3613 | [0.3569, 0.4561] | no |

"suggestive" = outside the control range for both ZL and IT, but at least one
control's bootstrap CI overlaps. Pass counts (Voynich value inside the
control range): **ZL 9/17, IT 12/17**.

### 17 signatures, natural layout (`natural`)

| signature | ZL | IT | LATIN | ITALIAN | NAIBBE | TIMM | control range | verdict |
|---|---|---|---|---|---|---|---|---|
| 1_immed_rep_ratio | 3.735 | 3.231 | 0.0 | 0.246 | 0.097 | 81.2 | [0.0, 81.2] | no |
| 2_adj_edit12_excess_pp | 3.97 | 4.82 | -0.35 | -3.43 | -0.35 | 24.19 | [-3.43, 24.19] | no |
| 3_intra_line_seam_bits | 0.1888 | 0.1576 | 0.0407 | 0.0767 | 0.0047 | 0.0084 | [0.0047, 0.0767] | **discriminative** |
| 4a_post_break_q_after_y | 0.1299 | 0.1418 | 0.0 | 0.0 | 0.2174 | 0.0278 | [0.0, 0.2174] | no |
| 4b_pre_break_len_diff | -4.935 | -5.067 | -5.842 | -4.517 | -5.239 | -5.6 | [-5.842, -4.517] | no |
| 5_line_start_dys_rate | 0.4345 | 0.4637 | 0.1213 | 0.1818 | 0.2763 | 0.1627 | [0.1213, 0.2763] | **discriminative** |
| 6a_full_line_last_len_diff | -0.366 | -0.386 | 0.364 | 0.252 | -0.154 | 0.038 | [-0.154, 0.364] | suggestive |
| 6b_line_end_m_rate | 0.1612 | 0.1778 | 0.1667 | 0.0 | 0.0066 | 0.0923 | [0.0, 0.1667] | no |
| 7_peeled_core_lag1_bits | 0.042 | 0.0393 | 0.0096 | 0.0449 | 0.0114 | 0.0279 | [0.0096, 0.0449] | no |
| 8_mean_word_len | 4.957 | 5.073 | 5.999 | 4.587 | 5.237 | 5.65 | [4.587, 5.999] | no |
| 9_char_cond_entropy_bits | 2.1128 | 2.1065 | 3.2846 | 3.1298 | 2.1073 | 3.2458 | [2.1073, 3.2846] | no |
| 10_type_token_ratio | 0.3492 | 0.3574 | 0.4291 | 0.3542 | 0.3742 | 0.6542 | [0.3542, 0.6542] | no |
| 11_hapax_type_share | 0.7029 | 0.6965 | 0.698 | 0.7238 | 0.6772 | 0.7272 | [0.6772, 0.7272] | no |
| 12a_hollow_mid_6_20_share | 0.2444 | 0.2399 | 0.2123 | 0.1972 | 0.1372 | 0.0753 | [0.0753, 0.2123] | suggestive |
| 12b_core_gt20_share | 0.308 | 0.2979 | 0.2137 | 0.3553 | 0.3579 | 0.0152 | [0.0152, 0.3579] | no |
| 13_hapax_mid_to_edge_ratio | 0.577 | 0.586 | 0.766 | 0.819 | 1.397 | 0.826 | [0.766, 1.397] | **discriminative** |
| 14_cross_half_type_exist | 0.3717 | 0.3637 | 0.3935 | 0.3597 | 0.4656 | 0.3614 | [0.3597, 0.4656] | no |

Pass counts: ZL 11/17, IT 10/17.

### Which signatures are discriminative

- **Robust across both layouts: only 3 (`intra_line_seam_bits`).** ZL 0.1888
  and IT 0.1475-0.1576 against a control maximum of 0.0638-0.0767 (Italian).
  ZL is 6/6 (highest) and IT 5/6 in both layouts; the nearest control is
  Italian, still 2.0-3.0x lower. The within-line last-glyph -> first-glyph
  dependency is the one signature of the 17 that survives every control.
- **Layout-dependent:** 5 (`line_start_dys_rate`) is discriminative only in
  the natural layout (CIs overlap NAIBBE/TIMM in the primary layout);
  13 (`hapax_mid_to_edge_ratio`) only in the natural layout (it is driven by
  ZL's 0.577 vs IT's 0.989 disagreement, and in the primary layout the CIs
  overlap all controls).
- **Suggestive in the primary layout:** 5, 10, 12a (outside the control range
  for both transliterations but CI-overlapping).
- **Currier B secondary check** (ZL_B layout, no bootstrap; `data/currier_b.json`):
  range rule holds for 3, 4a, 9, 10, 12a; pass counts ZL_B 7/17, IT_B 12/17.
  Signature 9 becomes discriminative there (ZL_B 2.004, IT_B 2.008 vs control
  minimum 2.095), because Currier B has lower character entropy than A.

### Where the Voynich falls

- On 3, 5, 12a and (primary only) 7 the Voynich is at or near the **top** of
  the six-corpus order; on 6a, 10 and 13 it is at the **bottom**.
- It is **not** separable on the classic low-entropy signature 9:
  NAIBBE reaches 2.0985-2.1073, statistically indistinguishable from
  ZL (2.1128) and IT (2.1037-2.1065); Latin, Italian and Timm are 1.0-1.2 bits
  higher. The verbose homophonic cipher reproduces the Voynich's character
  entropy, and only that.
- It is **not** separable on the repetition signatures 1-2 either, but in the
  opposite direction: the Timm generator overshoots (154.5 and 20.7 against
  ZL 3.7 and 4.0), so the Voynich's repetition is unremarkable once a
  self-citation generator is in the control set.
- The profile distance (z-scored over the six corpora, Euclidean to the
  ZL/IT midpoint) ranks **ITALIAN closest** to the Voynich in both layouts
  (4.42 primary, 4.87 natural). In the primary layout the rest is NAIBBE
  (5.04), LATIN (5.59), TIMM (7.06); in the natural layout LATIN (5.70),
  NAIBBE (5.74), TIMM (7.07). The ranking is descriptive and the differences
  are small.
- The two transliterations agree on 1, 9, 10, 11, 12a, 12b, 14, but their 95%
  CIs do not overlap on 3, 5, 6a, 6b and 13 (e.g. 13: 0.577 vs 0.989;
  6b: 0.161 vs 0.027; 5: 0.435 vs 0.257). For 3 both remain far above every
  control even so. Signatures where ZL and IT disagree cannot be treated as
  established Voynich properties.

Order null (within-line word shuffle, primary layout): signature 3 drops from
0.1888 to 0.0059 for ZL (and 0.1475 to 0.0057 for IT), 7 drops from 0.0420 to
0.0184 (0.0317 to 0.0064), confirming that 3 and 7 measure word-order
structure, not just frequency. By contrast the Timm generator's signature 1
only drops from 154.5 to 45.0 when shuffled.

## Limitations

- Four controls only; "outside the range" is a rank criterion, not a test.
- The 17 signatures are strongly correlated; 9/17 or 12/17 pass counts do not
  mean 9 or 12 independent pieces of evidence (same caveat as PR #8).
- Signatures 1, 2, 3 and 7 contain internal random shuffles (6 draws), so they
  carry Monte Carlo noise; the port matches exp16 to <= 0.14 on 1-2 and
  <= 0.0015 on 3 and 7.
- The bootstrap is biased upward for MI-type signatures when resampled lines
  are duplicated; CI overlap comparisons are affected by that bias.
- `peel_skeleton` is defined on EVA glyphs; applying it to Latin/Italian
  orthography is an adaptation. `para_end` is unknown. Break is line end
  only. Layout matters: the verdict changes for signatures 5, 6a, 10 and 13.
- The equal-size cut (11,500 tokens) keeps ~1,358 lines per corpus at a stride; different cuts would change size-dependent signatures.

## Next test

1. Reproduce the exact exp16 Currier B protocol for all six corpora with
   authentic IVTFF breaks and paragraph ends (the validation already matches
   the published ZL_B values), then repeat with Currier A.
2. Replace the range rule with a proper two-sample test on line-block
   resamples (e.g. a permutation test of ZL vs each control with 1,000 block
   permutations), correcting for the 17 correlated signatures by reporting
   the full null distribution of the pass count instead of a per-signature
   threshold.
3. Add other verbose ciphers (Rugg, homophonic-nomenclator) and a stateful
   table generator to the control ensemble, since NAIBBE is the control that
   blocks 9 and TIMM the one that blocks 1-2.

## Files

`PRE-REGISTRATION.md`, `REPORT.md`, `src/{vmetrics,run_battery,analyze,currier_b,validate_exp16,ivtff_lite}.py`,
`data/{results,bootstrap,shuffled,analysis,currier_b,validation_exp16_B}.json`, `data/table.md`.

Reproduce:

```bash
cd /home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16
python3 wave11/p-17-signature/src/run_battery.py --layout both --shuffle-control
python3 wave11/p-17-signature/src/run_battery.py --layout both --bootstrap 100 --bootstrap-shuffles 6
python3 wave11/p-17-signature/src/analyze.py
python3 wave11/p-17-signature/src/currier_b.py
python3 wave11/p-17-signature/src/validate_exp16.py
```
