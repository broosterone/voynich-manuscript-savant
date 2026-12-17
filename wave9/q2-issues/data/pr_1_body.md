La phase 18 ne disposait que d’un projet de protocole. Cette contribution ajoute deux solveurs par permutation (table distincte à l’initiale ou à la finale), leur calibration, les comparaisons sur pages réservées, un rapport illustré et les fichiers de reproduction. Le protocole et le code d’optimisation ont été figés localement avant la calibration ; les paramètres n’ont pas changé après observation des résultats.

Les 16 contrôles synthétiques retrouvent 99,9926 à 99,9954 % des lettres réservées. Sur le Voynich, seule la combinaison finale/modèle de langue latin remplit le critère exploratoire de poursuite : gains de 1,0038 et 1,1996 bits par fenêtre pour ZL/A et ZL/B, au-delà de chacun des 19 mélanges ; gains également positifs pour IT/A et IT/B. Ce résultat n’identifie pas le latin et ne valide aucune traduction.

Validation :
- 5 tests ciblés réussis, dont les positions, ruptures et alphabets incomplets.
- 284 ajustements et 6 260 056 prédictions de lettres réservées recalculés par un code de vérification distinct ; données et modèles partagés.
- 76 ensembles mélangés vérifiés pour les longueurs, barrières et fréquences par rôle avant filtrage.
- Intégrité des 1 771 fichiers historiques et des 319 fichiers de la nouvelle phase contrôlée ; les données et résultats des phases 1 à 17 sont inchangés.
- Vérification du diff sans erreur d’espacement et contrôle visuel de la figure.

Limites conservées : quatre clés par famille/langue portent sur seulement deux textes connus ; les pages réservées ont déjà été vues dans les phases antérieures ; ZL et IT transcrivent le même manuscrit. Les mélanges détruisent aussi la structure d’un générateur sans message. Leur filtrage des segments courts peut légèrement déplacer les fréquences réellement notées (écart L1 maximal de 212 occurrences), ce qui doit être corrigé dans une étude ultérieure. Aucune p-valeur ni confirmation linguistique n’est revendiquée.

Point d’entrée : [rapport de phase 18](https://github.com/alxbouchard/voynich-research/blob/codex/phase18-position-keys/voynich_phase18/RAPPORT.md). Les clés, sorties marquées NOT_TRANSLATION, scores de tous les redémarrages, erreurs et empreintes sont archivés. La prochaine piste documentée est une comparaison avec des générateurs sans message plus structurés et des partitions par cahier ; aucune phase 19 n’a été exécutée.
