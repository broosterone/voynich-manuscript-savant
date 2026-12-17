# Q02 - Pause without added ink: what can be settled without a real quill

2026-12-16 - Workstream Q02 of the Voynich assault - Folder `wave15/q02-pause-without-ink/` -
Deliverables: `PRE-REGISTRATION.md`, `src/`, `data/`, this report.

## Resume (francais)

**Question.** La pause sans encre ajoutee : mesurer les charges et les depots absolus sur plusieurs durees de repos, en controlant le contact et l'angle, avant d'attribuer une inversion a une plume reelle (Q02, docs/PISTES.md du projet voynich-research).
**Source.** L'entree Q02 de `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (statut partiel, vagues X1/X3) et les notes `suite/README.md`, `suite/ESSAI.md`, `suite/RIVALES.md`, `SUITE.md` du depot parallele.
**Donnees.** Aucune page du Voynich. Le modele a deux compartiments porte depuis la vague 6 (p = 1/3, lambda = ln2/5 s-1), le bruit du pilote D5 et les valeurs publiees du projet parallele.
**Methode.** Preinscription de sept predictions (P1-P7) : structure exacte multi-durees, alternatives par trempage, classifieur conjoint sur trois durees, canal de masse, filtre adapte.
**Resultats.** Les profils de pause a 1, 5, 10 et 15 s sont exactement proportionnels, de rapport (1 - exp(-lambda T)) : ecart maximal 1,2e-14 (seuil 1e-10), pour p dans {1/5, 1/3, 1/2} et lambda dans {ln2/10, ln2/5, ln2/2.5}. Les amplitudes 5/10/15 s valent 4:6:7 et redonnent lambda sans connaitre p (lambda chapeau = 0,13862944). Le point d'inversion est identique a toute duree (ecart <= 7,6e-9 mm) et varie de 23,51 a 55,84 mm selon p et lambda. Un trempage qui equilibre les compartiments donne un vecteur de rapports (1,1,1), contre (0,5 ; 0,75 ; 0,875) : l'ecart minimal est 0,125. Le classifieur conjoint sur trois durees separe toutes les histoires testees : erreur equilibree nulle sur 2000 repetitions (borne superieure 0,15 %), contre 0,18 % et 5,98 % pour un profil unique. La pause conserve la charge (1,1e-16 de C) ; un trempage ajoute exactement zC. Pour une marge de 3 sigma il faut une balance a 1,12 nL (z = 0,0069) a 9,20 nL (z = 0,0569), sachant que 1 nL pese 1 microgramme. Le filtre adapte exige 12,1 % d'erreur relative par tranche a 5 s, 21,2 % a 15 s et 30,4 % en conjoint, contre 2,905 % pour l'intervalle unique de 70-75 mm cite par ESSAI.
**Limites.** Le modele lineaire est un contre-exemple mathematique, pas une plume mesuree ; p et lambda sont arbitraires ; l'encre reelle sature ; aucun essai physique n'a ete fait.
**Prochain test.** Le banc ESSAI preinscrit : plumes reservees, charges verifiees, durees 5/10/15 s sans apport et trempages controles, volume mesure independamment du gris, plus un canal de masse.

## 1. Question and source

Q02 of the parallel project's register (`docs/PISTES.md`, 2026-12-16, state `open`):

> **La pause sans encre ajoutee.** Avec une main libre de ralentir, le troisieme trait peut aussi coincider. Dans une autre simulation, le bec recupere du liquide pendant le repos. On prevoit un excedent au debut puis un deficit local lorsque le trace se prolonge. Une autre loi de debit peut produire la meme inversion. Avant de l'attribuer a une plume reelle, il faudrait mesurer les charges et les depots absolus sur plusieurs durees de repos, en controlant le contact et l'angle.

The open-questions map records our status as **partial** (waves X1 refill visibility and X3 pause), with the note "X1/X3 characterise when the inversion is identifiable; no physical measurement". This report continues that line.

The question is a **measurement requirement on a physical quill**. The task for this workstream is therefore to close what text can close: fix the exact falsifiable predictions, the design that discriminates, and the precision a bench must reach, then state precisely what is missing.

## 2. What waves X1 and X3 already established

- **X1** (`wave6/x1-refill-visibility/REPORT.md`): a refill is not identifiable from a deposit profile in general. Pairs of histories (refill vs recovery, refill vs slower speed, one refill vs two) give the same profile to 1e-13 q0.
- **X3** (`wave6/x3-pause/REPORT.md`): with a single pause profile and D5 darkness noise, the "surplus then deficit" inversion is **not** a pause signature - a small dip inverts more strongly - and the late window that carries the inversion is at chance (AUC <= 0.68). The pause/dip separation was conditionally possible: BER 0.18% at sigma = 0.05, 5.98% at 0.082 (free-gain model), but collapsed (BER 0.27-0.50) for a tip-only dip, unknown long pause durations or strongly multiplicative noise.

X3 tested **one** pause duration at a time. Q02 explicitly asks for **several** pause durations and **absolute** charges. That is the new ground covered here.

## 3. Data and method

- No Voynich page, no image, no human participant. The only inputs are the parallel project's notes and our own model.
- Model: two-compartment linear exchange with tip share p, exchange rate lambda, capacity C = 484.816 nL, q0 = 8.0802 nL/mm at 5 mm/s; preparation 25 mm from a full pen; continuation 100 mm in 5 mm bins. Constants are the parallel project's choices, not measurements.
- `src/inkmodel.py` is copied unchanged from X3 (itself a port of `ink.js` + `suite/rest.js`). `src/q02.py` generalizes the same matrix-exponential step to arbitrary p and lambda and implements the seven pre-registered predictions.
- All thresholds were written in `PRE-REGISTRATION.md` before the code ran.

## 4. Results

### 4.1 P1 - Exact proportionality across pause durations

For fixed preparation, the lifted exchange is a linear flow with a single non-zero eigenvalue (-lambda), and the subsequent deposit is a linear functional of the state. Hence, exactly:

`D_T(s) - D_0(s) = (1 - exp(-lambda T)) x (D_eq(s) - D_0(s))`

for **any** p, lambda, speed and gain. This is the formal version of ESSAI's prediction (ii) ("les differences ... doivent decroitre selon un rapport commun compris entre zero et un").

**Result: 36/36 cells pass; the largest deviation over the 9 (p, lambda) configurations and T in {1,5,10,15} s is 1.2e-14 of the reference amplitude, against a threshold of 1e-10.** The proportionality does not depend on the arbitrary parameters p and lambda - it is structural.

### 4.2 P2 - The amplitude ratios are 4:6:7, and lambda is recoverable without p

With T = 5, 10, 15 s the amplitudes are in the ratio (1-1/2):(1-1/4):(1-1/8) = **4:6:7**.

**Result: for p in {1/5, 1/3, 1/2}, A5/A10 = 0.66666666666666, A10/A15 = 0.85714285714286, A5/A15 = 0.57142857142857 (all within 1e-10 of 2/3, 6/7, 4/7), and lambda_hat = -ln(A10/A5 - 1)/5 = 0.1386294361 = ln2/5 within 1e-8.** The ratio structure is invariant to p, gain, speed and q0, so a bench that measures amplitudes at three durations estimates lambda with no other knowledge.

### 4.2b P3 - The crossing is duration-invariant but configuration-dependent

**Result: for each of the 9 configurations, the zero crossing s* agrees across T = 1, 5, 10, 15 s to <= 7.6e-9 mm (threshold 0.02 mm).** The published value for p = 1/3, lambda = ln2/5 is 37.007 mm; we find 37.002 mm (difference 0.005 mm, inside the grid tolerance). Across the 9 configurations s* ranges from **23.506 to 55.836 mm** (spread 32.33 mm, threshold >= 1 mm). This is exactly ESSAI's prediction that the crossing stays fixed when only the rest duration changes, and RIVALES' argument that the position depends on the exchange geometry.

### 4.3 P4 - A dip has a flat duration dependence

A rest followed by an equilibrated dip resets both compartments to (f, f), erasing T. **Result: the profiles are identical across T (max deviation exactly 0.0), the amplitude ratio vector is (1, 1, 1) for every f in {0.7431, 0.75, 0.775, 0.8}, and its smallest component gap to the exchange vector (0.5, 0.75, 0.875) is exactly 0.125 (threshold 0.124).** In words: the zero-added dip produces the *strongest* exchange-like inversion (it equals the infinite pause) yet has no duration dependence at all. Duration structure, not the inversion, is the discriminator.

### 4.4 P5 - Joint classification over three durations

Pre-registered BIC-GLRT on three independent runs (T = 5, 10, 15), each with free gain and offset, H_B = shared equilibrated dip, 2000 replicates per cell.

| sigma_D | BER at z = 0 (multi) | BER at z = 0 (X3 single) | ratio | worst 95% upper bound |
|---|---:|---:|---:|---:|
| 0.05 | 0.0 (0/2000) | 0.0018 | 0.0 | 0.0015 |
| 0.082 | 0.0 (0/2000) | 0.0598 | 0.0 | 0.0015 |

Every z in the grid gives 0 errors at both sigmas; the pre-registered verdict is **superior** (BER_multi <= 0.5 x BER_single at both sigmas), with z* = 0 (all dips separated). With lambda profiled instead of known, BER at z = 0 is also 0.0 at both sigmas.

**Controls (sigma = 0.05):** full dip called H_B 100% (pre-registered >= 99%); null H_A vs H_A gives BER exactly 0.5 and false-positive rate 0; the no-exchange pause is never called H_B (0%); the one-reservoir rate x1.5 rival is never called H_B (0%), as in X3.

**Post hoc, not pre-registered - tip-only dip** (`data/explore_tip_only.csv`): call-B rates at sigma = 0.05 / 0.082 are 0.0 / 0.0 (z = 0.0069), 0.011 / 0.074 (0.0319), 0.99 / 0.91 (0.0569), 1.0 / 1.0 (0.1069). The multi-duration design largely rescues the tip-only case that destroyed X3's single-profile verdict for z >= 0.0569, but small tip-only additions remain mostly missed.

**Important scope limit:** this design needs the pause durations to be *known and controlled*. A manuscript page never gives them; the improvement applies to a bench, not to a scan of the Voynich.

### 4.5 P6 - Absolute charge: what a mass channel must resolve

- **Pause conserves charge:** max |total(T) - total(0)| = 1.1e-16 of C across all T and (p, lambda) (threshold 1e-15).
- **A dip adds exactly zC:** 3.345, 15.466, 27.586, 51.827, 76.068, 100.308, 124.549 nL for the z-grid, matching the X3 table (3.35 ... 124.55) within 0.01 nL.
- **Required mass-channel SD for a 3-sigma separation from a pause:** 1.12 nL (z = 0.0069), 5.16 nL (0.0319), 9.20 nL (0.0569), 17.28 nL (0.1069). For ink of density 1 g/mL, 1 nL weighs 1 microgram, so the first row needs a 0.1-1 microgram balance.

This is the decisive channel: it does not rely on shape, gain, speed or saturation at all.

### 4.6 P7 - How precise must a deposit-only bench be?

Matched-filter power at alpha = 0.05 (free gain and offset per run, known shape), 80% power:

| design | required per-bin relative SD |
|---|---:|
| T = 1 s | 3.13% |
| T = 5 s | 12.09% |
| T = 10 s | 18.14% |
| T = 15 s | 21.16% |
| joint 5+10+15 s | 30.38% |

The joint/single ratio is 2.51247 against the exact predicted 2.5125. For comparison, ESSAI's single 70-75 mm interval needs 2.905% relative error to keep 7.067 vs 6.668 nL ordered; using all 20 bins with the known shape relaxes this by a factor ~4 at 5 s. The D5 central per-bin noise is 12.7% and the pessimistic bound 20.9%: a single 5 s profile on scans is marginal, the joint design is comfortable, and a bench with a controlled volume channel is far inside.

Note on a pre-registration slip, reported honestly: `PRE-REGISTRATION.md` section P7 stated "if the 5 s requirement exceeds 5% the profile-only route on scans is impractical". That inequality is backwards - a *larger* tolerated error is an *easier* measurement. The number 12.09% should be read as: at 5 s the profile-only detection is at the edge of D5 noise; the joint design is not. Both readings are recorded in `data/power_summary.json`.

### 4.7 Controls

- **C1 port:** all 16 reference checks pass - the 12 published values of X3's port to 2e-9, and ESSAI's numbers (6.668 nL post-pause vs 7.067 nL no-pause in the 70-75 mm bin, 2.905% relative margin there, 16.41% in the first bin) to 6e-4.
- **C2-C5:** identical histories differ by exactly 0; stroke volume conservation is at the floating-point floor; a no-exchange pause gives exactly zero difference for every T; the full dip is called H_B 100%.

## 5. Verdict on Q02

**Q02 cannot be closed from text, and this is not a limitation of effort but of kind: it asks for measured absolute charges and deposits on a real quill with controlled contact and angle.** No text, and no existing Voynich image, contains those measurements.

What is now established instead (all pre-registered and passing):

1. **The exact signature a bench must test:** proportionality of profiles across durations with ratio (1 - exp(-lambda T)); for T = 5/10/15 s the sharp 4:6:7 amplitude prediction; a duration-independent crossing; and flat duration dependence (1,1,1) for any dip. These turn ESSAI's informal predictions into numbers with tolerances.
2. **The discriminating design:** three durations plus a mass channel. The multi-duration shape test separates pause from dip at zero error even at pessimistic D5 noise, where a single profile errs 6-10%; the mass channel separates them by conservation alone.
3. **The precision requirements:** per-bin deposit error <= 12% at 5 s (jointly 30%), and a mass-channel SD <= 1.1 nL to resolve the smallest non-trivial dip, <= 9.2 nL for the largest dip that a single profile confuses with a pause.

What is missing is physical, and no further text-only work can supply it:

- a real quill and ink, with p and lambda **measured** (they decide the crossing position, the amplitude, and the dip-loading verdict);
- the dip-loading model (how ink splits between tip and upper compartment on dipping) - X3 showed the whole identifiability verdict flips between equilibrated and tip-only dips;
- controlled contact, angle, speed and evaporation, which a historical page never provides;
- an absolute mass/volume channel independent of grey level (the only assumption-free discriminator);
- a saturation calibration of ink darkness against deposited volume.

Images cannot substitute: on a page the gain, speed and pause locations are unknown, the effect is at or below scan noise, and X3's late-window AUC for the inversion itself is <= 0.68.

## 6. The bench this specifies (pre-registered summary)

Reserved quills and supports; charge verified before each stroke; durations 5/10/15 s lifted without ink contact, random order, plus short-lift and true-dip controls; fixed trajectory, speed, pressure, angle; volume measured independently of grey level; mass of the pen before and after each rest. Decision rules: exchange if amplitude ratios match 4:6:7 (and 1:1:1 is rejected) with zero mass change; refill if the mass rises by the added amount; single reserve if all durations coincide. The full tolerance analysis is in section 4.

## 7. Limitations

- The two-compartment linear model is a mathematical counterexample, not a fitted quill; p and lambda are arbitrary and the exchange could be nonlinear or accompanied by evaporation.
- Darkness is assumed linear in deposit; real ink saturates, which would compress the early differences and weaken the classifier.
- The Monte Carlo assumes iid Gaussian noise across bins; real strokes have correlated width and pressure.
- The matched-filter power assumes homogeneous per-bin noise; proportional (heteroscedastic) error would be more favourable.
- The P5 improvement requires known pause durations; it says nothing about a manuscript.
- No physical measurement was made. No Voynich page was scored.

## 8. Next test

The physical bench is the only next step, and it is pre-registered here: measure paired rests of 5, 10 and 15 s without ink contact against controlled dips on the same quill, with a mass channel, and test the 4:6:7 ratio and the flat-dip prediction. A second, independent next step on the manuscript side is the X1/BORNE bound (a sufficient condition on total deposited volume versus capacity that does not depend on the speed history); it does not touch Q02's attribution problem.

## 9. Files

- `PRE-REGISTRATION.md` - hypotheses, thresholds P1-P7, controls and verdict rules, written before the runs.
- `src/inkmodel.py` - two-compartment model, copied unchanged from `wave6/x3-pause/src`.
- `src/q02.py` - generalized model (any p, lambda), all sections: port, structure, dip, mass, power, multi, controls, tip-only exploration.
- `data/` - port_check.json, p1_proportionality.csv, p2_ratios.csv, p3_crossing.csv, structure_summary.json, p4_dip_duration.csv, dip_summary.json, p6_mass.csv, mass_summary.json, p7_power.csv, power_summary.json, p5_multi_error_rates.csv, p5_verdict.json, multi_controls.json, explore_tip_only.csv.
  Every table is reproduced by `cd src && python3 q02.py` (sections `port structure dip mass power multi controls`; the tip-only exploration by `python3 -c "import q02; q02.explore_tip_only()"`).
