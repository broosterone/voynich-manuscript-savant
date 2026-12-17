La phase 21 fusionnait encore des mots voisins. Cette phase conserve ses clés et toutes ses frontières, puis autorise des coupures supplémentaires soutenues par le contexte de lettres et une segmentation exacte sous contraintes.

Le réglage est choisi sur 48 anciens passages : six fusions corrigées sans nouvelle fausse coupure. Le protocole et le code sont ensuite figés dans `9f96418`, avant sélection de douze nouvelles paires de passages et génération de leurs clés. Les sources de phases 20 et 21 sont exclues avec une marge de 50 mots.

Sur les douze transferts, aucun changement : 126 frontières oubliées et 103 fausses coupures avant/après. Les deux méthodes retrouvent 6 008/6 026 lettres (99,70 %) et passent les deux seuils dans 6/12 cas. Sur les nouveaux passages d'ajustement des clés, une fusion est corrigée mais deux fausses coupures sont ajoutées. La correction n'est donc pas retenue comme amélioration, et aucun essai Voynich n'est effectué.

Validation : 256 contextes recomptés indépendamment ; 48 tests courts et 6 144 partitions candidates ; 96 sorties rescoring et 96 optima Python indépendants, écart maximal 4,09e-12 ; provenance des 24 extraits, nouvelles clés et absence des vérités dans la recherche vérifiées. Inventaire de 150 fichiers vérifié, inventaires des phases 20 et 21 intacts, 187 liens locaux contrôlés.

L'addendum déclare le lanceur ajouté après les résultats pour corriger un conflit de noms de modules dans l'audit, sans modifier le vérificateur figé, les calculs ni les paramètres. Le diagnostic postérieur (123/126 omissions sous le seuil de contexte) est explicitement séparé du protocole.

Rapport : `voynich_phase22/RAPPORT.md`. Cette PR est empilée sur la phase 21 (#4). Les contrôles restent internes, en langue connue, sur deux œuvres et une famille de chiffre ; aucune traduction n'est revendiquée.
