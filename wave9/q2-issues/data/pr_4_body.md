Le modèle de phase 20 devait découper les formes absentes du dictionnaire en fragments connus. Cette phase permet des mots inconnus entiers, évalués par leur orthographe, leur longueur et une classe lexicale apprise sur les seuls corpus d'entraînement.

Les 24 anciens passages servent au développement de 16 réglages. Le modèle, le générateur et le vérificateur sont ensuite figés dans 8456988 avant sélection ou ajustement des nouveaux chiffrés. Douze nouvelles clés et paires de passages sont testées ; les anciens extraits sont exclus avec une marge de 50 mots.

Sur ces mêmes nouveaux passages, le modèle ouvert améliore le F1 des espaces dans 12/12 cas (moyenne 0,8941 contre 0,6556) et passe les deux seuils dans 5/12 cas contre 0/12 pour le modèle fermé. Il restitue 6 015/6 024 lettres (99,85 %). Les correspondances des signes observés sont exactes dans les douze contrôles ; neuf erreurs de transfert concernent des signes jamais observés pendant l'ajustement. Les six contrôles latins échouent encore au seuil des espaces, même à lettres correctes connues. Aucun essai Voynich.

Validation :
- 32 contrôles courts, 4 096 segmentations énumérées ; C++ et calcul Python concordent.
- 120 sorties recalculées, 48 optimums ouverts revérifiés ; écart maximal de score 6,82e-12.
- Sources, disjonction des passages, exclusions, clés nouvelles et gel du code vérifiés.
- Inventaire de 229 fichiers validé ; les 226 fichiers inventoriés de phase 20 sont inchangés ; figure inspectée.

La diminution des coupures superflues (1 302 à 104) s'accompagne de davantage de séparations oubliées (71 à 140). Le rapport conserve ce compromis, les échecs et les limites du score pondéré. Cette PR repose sur la branche de phase 20 et n'annonce aucune traduction.
