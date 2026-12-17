La recherche de clé devait être calibrée avant toute application au Voynich. Cette phase teste douze substitutions bijectives latines et italiennes sans espaces, avec une clé inconnue du solveur, puis transfère chaque clé sans réajustement à un second passage. Le protocole et le moteur sont figés dans be58b42 avant génération et ajustement.

Le bras à découpage exact restitue 5 983/6 028 lettres réservées (99,25 %) et améliore le F1 des espaces dans 11/12 cas face au découpage glouton. Mais un seul contrôle satisfait simultanément les seuils de 95 % pour les lettres et 0,90 pour les espaces : aucune application au manuscrit. La récupération des lettres vient surtout de l'initialisation par quatre caractères ; le dictionnaire incomplet et une préférence erronée du score restent documentés.

Validation :
- 28 contrôles de développement ; 12 recherches initiales et 24 affinages.
- 96 sorties recalculées par un second code ; 48 optimums de segmentation vérifiés ; écart maximal de score 5,46e-12.
- 24 extraits vérifiés contre les sources, partitions disjointes, douze clés distinctes et code figé inchangé.
- Inventaire de 226 fichiers vérifié ; inventaire de phase 19 préservé ; figure inspectée.

Comprend le diagnostic anglais préparatoire, les contrôles complets, le rapport, le code et la documentation. Les modèles NYT restent exclus. Cette PR repose sur la branche d'audit des méthodes codex/research-methods-20261030.
