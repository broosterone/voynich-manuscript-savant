# Trois extensions à la physique de la plume : recharge, borne d'encre et pause

**16 décembre 2026 · Extension indépendante de [`research/2026-12-16-physique-de-la-plume/`](https://github.com/alxbouchard/voynich-research/tree/main/research/2026-12-16-physique-de-la-plume) · Simulations de modèle, aucun nouveau relevé sur le manuscrit**

[Résumé en une page](RESUME.md) · [Correspondance avec les pistes du dépôt](TABLE-PISTES.md) · [Méthodes et reproduction en anglais](METHODS.md) · [Protocoles datés](PRE-REGISTRATION.md)

**Verdict en une phrase :** dans le modèle à deux compartiments du projet hôte, une recharge n'est **pas** identifiable en général à partir du seul profil de dépôt ; la borne de conservation `M <= (n+1) C` est **exacte** et robuste à la vitesse, à l'évaporation et au ménisque ; et l'inversion de dépôt attribuée à une pause n'est **pas** une signature de la pause, la séparation des deux histoires n'étant possible que sous conditions.

## Ce qui vient du projet hôte et ce qui est nouveau

Ce dossier prolonge trois documents d'Alex Bouchard, lus le 16 décembre 2026 dans `alxbouchard/voynich-research` (branche `main`, commit `816e49d80f5451d258511b551060feb070ea9d41`) :

- `research/2026-12-16-physique-de-la-plume/QUESTIONS.md` : plan de calcul « Une recharge est-elle toujours visible ? » ;
- `research/2026-12-16-physique-de-la-plume/BORNE.md` : borne par conservation ;
- `research/2026-12-16-physique-de-la-plume/SUITE.md` et `suite/README.md` : troisième trait, test du repos ;
- `docs/PISTES.md`, section « La pause sans encre ajoutée ».

**Ce qui reste au projet hôte :** le modèle à deux compartiments, ses constantes (`p = 1/3`, `lambda = ln2/5` s⁻¹, loi de demande de Kim et coll. 2011), les exemples publiés et la formulation des questions. Rien de cela n'est revendiqué ici.

**Ce qui est ajouté par cette contribution :** les trois protocoles datés, les calculs d'extension, le code, les contrôles et les verdicts ci-dessous. Travail d'extension réalisé par Matevž Gačnik avec **Brooster One** (agent OpenClaw, modèle SubQ Savant 1.4), le 16 décembre 2026. Les documents techniques en anglais de chaque module (`x1-refill-visibility/REPORT.md`, etc.) distinguent explicitement reproduction, transfert de code et extension.

## 1. Une recharge est-elle toujours visible ? (X1)

**Verdict : non en général ; oui seulement si la vitesse est connue, ou après un assèchement complet.**

Douze prédictions préinscrites, toutes vérifiées (`src/x1/check.js` → `data/x1/`). L'observable est le volume déposé par millimètre, découpé en portions de 0,1 mm ; deux profils sont « identiques » à `10^-9 q0` près. Paires d'histoires différentes qui donnent le même profil :

| Cas | Résultat | Nombres |
|---|---|---|
| Débit constant, recharge en cours de trait (P3) | non identifiable | écart 0 ; `V` final 0,4667C dans les deux cas, alors que l'encre totale diffère |
| Débit constant, une recharge contre deux (P4) | événement oui, découpage non | redémarrage à 8 mm et 66 mm encrés dans les deux cas ; 1 contre 2 recharges ; écart 0 |
| Récupération capillaire contre recharge (P5, P10) | non identifiable | écart 0 ; encre totale finale 0,400C contre 0,800C (P5), 0,8199C contre 1,0699C (P10) ; `V` final égal |
| Recharge contre ralentissement (P6) | non identifiable | écart max `2,06×10^-13 q0` sur 200 portions ; vitesse 3,1187 → 2,5055 mm/s ; dépôt total 0,137430 µL dans les deux cas |
| Saut de rapport 3 (P8) | ambigu | écart `5,15×10^-14 q0` ; vitesse construite dans [1,049, 5,0] mm/s |
| Recharge pendant saturation à 15 % (P11) | non identifiable | écart 0 ; `V` final 0,3667C dans les deux cas |

Cas positifs : à vitesse connue (5 mm/s) et alimentation proportionnelle, une recharge cachée de 0,2C se voit exactement (résidu 0,2 `q0`, contrôle sans recharge `2,5×10^-15 q0`, P7). Un saut vers le haut de rapport 8 prouve un apport en `V`, car la vitesse seule ne peut changer le débit que d'un facteur `q(1)/q(10) = 5,39855` au plus (P9) ; un saut de rapport 3 ne le prouve pas (P8). Le contrôle de la tâche (même réserve, encre totale cachée différente) donne un écart exactement nul.

Le troisième trait de [SUITE.md](https://github.com/alxbouchard/voynich-research/blob/main/research/2026-12-16-physique-de-la-plume/SUITE.md) est reproduit : après la paire P6, 30 mm à 5 mm/s déposent 0,136686 µL contre 0,082611 µL, rapport 0,604388 `= 2 - e^{1/3}` (le document annonce 39,6 % de moins). Cela confirme que l'information existe au-delà du profil initial, mais il faut imposer le trait suivant.

**Contrôles numériques :** solveur RK4 indépendant (8 sous-pas par portion) d'accord à `2×10^-13 q0` ; convergence 4/8/16/32 sous-pas : 1,37 / 2,06 / 2,75 / 2,75 ×10⁻¹³ `q0` (plancher flottant) ; bilan de masse, pire résidu `1,86×10^-15 C` sur 18 exécutions.

## 2. Quand la quantité d'encre impose-t-elle un apport ? (X2)

**Verdict : la borne `M <= (n+1) C`, donc `n >= max(0, plafond(M/C) - 1)`, est répliquée exactement, et elle survit aux trois extensions testées.**

- **Arithmétique exacte** (fractions `BigInt`) contre un programme dynamique exhaustif : 7 500 couples `(M,C)` (`C = 1..60`, `M = 0..4C+2`), **0 divergence**.
- **Fenêtre à un seul apport :** 2 460 cas énumérés par force brute (`C = 1..40`, `M = 1..3C`), **0 divergence** ; pour `M = 40`, `C = 30`, fenêtre `[10, 30]`.
- **Nombres publiés retrouvés :** bornes `0,0,1,1,2,0`, sensibilités `1,1,1,0,0`, seuil `1/7`, décomptes `1 455` couples et `465` fenêtres ; le `bounds.js` source, exécuté inchangé, redonne la même sortie.
- **Cas limites exacts :** `M = 0` → 0 ; `M = C` → 0 ; `M = C+1` → 1 ; `M = (n+1)C` → `n` ; `M = (n+1)C+1` → `n+1` ; `M = 40/3`, `C = 10/7` → 9 ; entiers au-delà de la précision flottante.
- **Contrôle de puissance :** le même programme dynamique comparé à la formule fausse `plafond(M/C)` donne 630 désaccords sur 650 couples.

Extensions (`src/x2/ext-*.mjs`) :

- **(a) Vitesse variable.** La borne ne dépend que du dépôt total, donc aucun profil de vitesse ne la change. Ce qui change est la fenêtre en distance, obtenue par `D(s) = ∫ q(v) ds`. À vitesse moyenne égale (5 mm/s) sur 20 mm, les dépôts valent 0,161605 / 0,178078 / 0,221256 / 0,232342 µL (+10,2 %, +36,9 %, +43,8 %) : `q` étant convexe, estimer `M` par la vitesse moyenne sous-estime le dépôt (écart de Jensen jusqu'à 0,070737 µL) et peut manquer une recharge imposée.
- **(b) Évaporation, masse conservée.** La borne en volume survit (`M_v <= (n+1) C`) ; 10 000 trajectoires aléatoires, 0 violation, 0 défaut de bilan. La localisation se resserre : `[15, 25]` au lieu de `[10, 30]` pour `M = 40`, `C = 30` avec 0,2 d'évaporation par unité déposée. En masse de pigment, `M_p <= P0 + n c0 C` ; après préconcentration entre deux trempages, `P0 = 50` alors que le compte naïf à une charge donnerait 30 (le compte qui inclut tous les trempages donne 60).
- **(c) Ménisque.** Avec `C_int = 30`, `m = 10`, une plume dépose 40 sans recharge : compter la seule capacité intérieure impose faussement une recharge pour tout `M` dans `(30, 40]`. La fenêtre à un apport avec `C_int + m` est vérifiée sur 450 cas, 0 divergence ; le ménisque se dépose en premier, ce qui déplace la fenêtre en distance (`[1, 32]` mm au lieu de `[5, 40]` mm dans l'exemple du rapport).

**Aucun décompte sur le Voynich n'en découle** : `M` et `C` n'y sont pas mesurés, et le gris d'un pixel n'est ni un volume ni une masse.

## 3. Une pause sans encre se distingue-t-elle d'une recharge ? (X3)

**Verdict : l'inversion elle-même n'est pas identifiable ; les deux histoires ne se séparent que sous conditions.**

Le modèle à deux compartiments est porté sans changement et vérifié sur 12 valeurs publiées à `2×10^-9` près avant tout essai. Pour une pause de 5 s, le dépôt dépasse la continuation sans pause de 15,64 nL cumulés au maximum (à 35 mm), puis passe localement en déficit (−0,399 nL par tranche de 5 mm vers 70 mm), l'excédent cumulé valant encore +11,43 nL à 100 mm (croisement analytique à 37,007 mm).

**Mais l'inversion n'est pas propre à la pause :** un trempage qui équilibre les compartiments sans ajouter d'encre renverse davantage (+31,28 nL au maximum, +22,86 nL à 100 mm, −0,798 nL local). Un trempage au-dessus de `f ≈ 0,85` ne renverse plus du tout.

Classifieur GLRT/BIC préinscrit, 2 000 répliques par cellule, bruit additif :

| Condition | Erreur équilibrée (trempage z = 0) | Verdict préinscrit |
|---|---|---|
| `sigma = 0,05` (bruit central), gain et offset libres | 0,18 % | identifiable |
| `sigma = 0,082` (borne pessimiste) | 5,98 % | partiellement identifiable (`z* = 0,0069`, 2,7 % de la famille) |
| Fenêtre tardive seule (25-100 mm) | AUC ≤ 0,68, soit le hasard | inversion non observable |

La fenêtre tardive qui porte l'inversion n'apporte presque rien : le pouvoir du classifieur vient de la courbure sur tout le profil, ancrée par les portions précédant l'événement. Le reste est conditionnel : si le trempage ne remplit que le bec, l'erreur reste exactement de 50 % jusqu'à `z = 0,057` ; si la durée de pause est inconnue et longue, une pause de 10 s est prise pour une recharge dans 10 à 11 % des cas au bruit pessimiste ; avec un bruit multiplicatif fort (log-écart 0,209), l'erreur monte à 27 % au lieu de 6 %. Contrôles : trempage complet appelé « recharge » 100 % du temps, pause contre elle-même 50,0 %, pause sans échange et rival à une réserve (`×1,5`) appelés « pause » 100 %.

Trois vérifications exploratoires (non préinscrites) : paramètres du modèle inconnus → erreur 2,1 % / 14,1 % ; bruit corrélé AR(1) → 1,8 % / 10,0 % ; sans segment antérieur → 30,7 % / 43,1 %.

## Ce que ces calculs ne disent pas

- Aucune page, main ou intention du Voynich n'est classée. Aucun scan n'est analysé dans ce dossier.
- Le pilote de l'étude 161 et ses seuils sont inchangés : `DECISIONS.md` n'est ni modifié ni interprété ici.
- Le modèle est un contre-exemple mathématique, pas une plume ajustée. La loi de demande vient d'un stylo-plume moderne sur support modèle ; les vitesses `[1, 10]` mm/s sont une fenêtre numérique, pas une plage historique.

## Limites

- Modèle à une pointe effective (X1) ou à deux compartiments idéalisés (X3) ; pas de pression, d'angle, d'usure, d'évaporation ni de géométrie du bec. X3 suppose le bruit additif indépendant (sauf vérification AR(1)), la noirceur linéaire en dépôt et l'emplacement de l'événement connu.
- La borne (X2) est nécessaire, pas suffisante ; les extensions sont au niveau du modèle (loi de demande quasi statique, ménisque réservoir fixe, évaporation linéaire au dépôt).
- Les valeurs de bruit de X3 viennent d'une mesure sur un scan de f76v (médiane de noirceur 0,3926 ; écart robuste 0,082 ; 5 691 composants) : elles majorent sans doute le bruit de scans neufs à 1200 ppp.
- Les estimations de Monte-Carlo ont une erreur type d'environ 0,005 sur une erreur de 0,05.

## Prochain test

Un banc physique, pas une page : une vraie plume, une encre dont le dépôt est mesuré indépendamment de la noirceur (masse), des vitesses de contact fixes, des charges répétées identiques, des pauses appariées avec et sans trempage, et un témoin d'évaporation. Le but serait d'estimer `K`, `tau`, `C_int` et le ménisque, puis de vérifier si une recharge et une récupération de pause sont séparables en `V` au moins une fois. Côté manuscrit, l'information manquante reste une méthode d'imagerie calibrée en masse d'encre, qui n'existe pas à ce jour.

## Reproduction

Node.js v26.15.0, Python 3.14.4 avec NumPy 2.4.2. Graines fixées. Toutes les tables ont été régénérées le 16 décembre 2026 : identiques octet pour octet aux originaux, sauf `data/x1/results.json`, où un horodatage non déterministe a été retiré (tous les autres champs sont identiques).

```sh
# depuis la racine du dossier
(cd src/x1 && node check.js)
(cd src/x2 && node check-bound.mjs > ../../data/x2/x2-bound-results.json)
(cd src/x2 && node run-all.mjs     > ../../data/x2/x2-extensions.json)
(cd src/x3 && python3 run_all.py)
(cd src/x3 && python3 explore.py)
```

## Fichiers

- `CONTRIBUTION.md` - ce document (question et verdict en français).
- `RESUME.md` - résumé d'une page.
- `TABLE-PISTES.md` - chaque résultat relié à une piste du dépôt hôte, avec son état.
- `METHODS.md` - méthodes techniques et commandes, en anglais.
- `PRE-REGISTRATION.md` - index des trois protocoles datés (copies dans `prereg/`).
- `src/x1`, `src/x2`, `src/x3` - code nettoyé et autonome.
- `data/x1`, `data/x2`, `data/x3` - tables et JSON cités.
- `x1-refill-visibility/REPORT.md`, `x2-ink-bound/REPORT.md`, `x3-pause/REPORT.md` - rapports techniques d'origine, en anglais (les préinscriptions sont dans `prereg/`).

## Intégration proposée

Créer `research/2026-12-16-extensions-physique-de-la-plume/` et y placer ce dossier (ce document sous `RAPPORT.md`, `METHODS.md` à côté), sans modifier le dossier d'origine de la plume. Les sources du projet hôte ne sont pas recopiées : seules les sorties nécessaires au contrôle le sont. Le dépôt n'a pas de licence globale déclarée ; cette contribution est proposée pour intégration sous les termes du projet hôte, sans réclamer de droits sur ses documents ni sur ses fichiers tiers. Aucune image ni fichier restreint n'est inclus.
