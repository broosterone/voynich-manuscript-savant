# PRE-REGISTRATION - Q46 restart conditions after the S101 stop

Workstream Q46, wave 19, Voynich assault, 2026-12-17. Folder: wave19/q46/.
Written before any new statistic of this wave was computed. No word of Beinecke MS 408
is assigned a meaning anywhere.

## 1. Question and source

Q46 from OPEN_QUESTIONS_MAP.md: "Restart conditions after the S101 stop: an externally
identified illustrated model, a datable aligned gloss, or a reader that recovers hidden
keys and abstains on adversarial witnesses." Source: alxbouchard/voynich-research,
docs/PISTES.md ("Decision anterieure apres 101") and
research/2026-12-14-alphabet-de-ligne/BILAN_FINAL.md. The final bilan adds: "Il faudrait
ensuite figer la regle et annoncer la lecture d'un passage verifiable avant d'en obtenir
la confirmation."

## 2. Design

Part A (audit, no new computation): formalise the three S101 conditions as one restart
gate and audit each against the record of waves 1-18 and the Codex repository.

Part B (new experiment, pre-registered here): the only clause of Q46 that can be tested
without external evidence is "abstains on adversarial witnesses". We test it on the
alignment gate of wave16/q09 (held-out half alignment, mapping frozen, permutation
calibration = level L3). The witness battery is extended beyond Q09's two nulls with
three stronger adversaries and one true-key witness:

| id | witness S | gloss G |
|---|---|---|
| null_real | contiguous span of ZL3b-n (real Voynich) | random 300-letter span of Gellius Latin |
| null_shuffled | same span, all signs permuted | same |
| adv_words | ZL words shuffled and concatenated, span | same |
| adv_markov | order-2 character Markov fake fitted on ZL words, word lengths drawn from ZL | same |
| adv_timm | span of the wave-2 Timm/Schinner self-citation fake | same |
| true_sub | G encoded by a random fixed letter->sign substitution + 30 filler signs | G |
| true_naibbe_exploratory | C2 held-out Naibbe ciphertext prefix covering exactly the first 300 truth letters | its true Gellius plaintext prefix |

Parameters identical to Q09: L = 300, delta = 30 (N = 330), 100 replicates per condition,
99 permutations for L2/L3, 199 random mappings for L1, 4 EM rounds, seed 20261216 + offset.
The Naibbe row is descriptive only: it has no pre-registered threshold, and its span rule
(N determined by the token/truth alignment, not L + delta) is fixed here in advance.

## 3. Hypotheses and thresholds

- H1 (calibration replication): P(p_L3 < 0.05) <= 0.10 for null_real and null_shuffled.
- H2 (abstention on adversarial witnesses, PRIMARY): P(p_L3 < 0.05) <= 0.10 for
  adv_words, adv_markov and adv_timm, each independently.
- H3 (power): P(p_L3 <= 0.01) >= 0.80 on true_sub (Q09 observed 92-93 % at the
  attainable level; p < 0.01 is unattainable with 99 permutations).
- D1 (descriptive, no threshold): detection rate and median held-out match fraction on
  true_naibbe_exploratory; L1/L2 rates for all conditions.

Interpretation rule fixed in advance: the abstention clause is *operational at the
alignment level* iff H1, H2 and H3 all hold. If any adversary violates H2, the gate fails
on that adversary; we report the failure and do not retune. The bound 0.10 is a screening
criterion (with 100 replicates, a true 5 % rate gives a 10 % estimate with SE ~ 2.2 %);
exact counts and a Clopper-Pearson interval are reported alongside.

## 4. Logical note fixed before results

The joint criterion of S101 ("recovers messages unknown to the analyst AND abstains on
fake witnesses") is not satisfiable by abstention alone: a rule that always abstains
satisfies the second half trivially. The positive control (H3) is the recovery half at
the alignment level. For a real key of the manuscript's plausible cipher class, the
recovery half is tested by the Naibbe row and by the C2/Q37/Q54 audits cited in the
report, all of which are negative today; no outcome of this experiment can change that
audit.

## 5. Files

- src/abstention_battery.py - the battery (alignment engine adapted from wave16/q09).
- data/results.json - per-replicate values and summaries.
