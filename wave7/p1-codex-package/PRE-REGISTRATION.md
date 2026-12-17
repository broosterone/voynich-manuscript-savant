# Préinscription - index des protocoles datés

**Aucune analyse nouvelle n'a été lancée pour cet emballage.** Les trois protocoles ci-dessous ont été écrits le 16 décembre 2026, avant les calculs correspondants, dans les dossiers de travail d'origine. Ils sont recopiés ici sans modification (octets identiques, empreintes ci-dessous).

| Copie | Protocole d'origine | Empreinte SHA-256 de la copie |
|---|---|---|
| `prereg/x1-recharge-visible.md` | X1, visibilité d'une recharge : loi d'alimentation, seuils `10^-9 q0`, fenêtre de vitesse `[1,10]` mm/s, P1-P12, critères d'abandon. | `f89ecc08df21d3323e766639363b3d2a0566cb387ef1311379a59f9de1587ac8` |
| `prereg/x2-borne-encre.md` | X2, borne d'encre : notation, H1-H6, contrôles C1-C7, contrôles de puissance et de limite. | `2e99d6cc72a7dcadb5cf9517e38a67054303221ec1cf414c6d4efa9195aae789` |
| `prereg/x3-pause-contre-recharge.md` | X3, pause contre recharge : hypothèses H_A/H_B, modèle d'observation O1/O2, grille de bruit, classifieur GLRT/BIC, échelle de verdict, contrôles. | `b6b9c6a5dd306203352dc28092696d11b76640c520a4987af4d65fb37216f205` |

## Ce qui était déjà connu avant ces protocoles

- X1 : les deux observations publiées de Kim et coll. (2011) et les documents `QUESTIONS.md`, `BORNE.md`, `SUITE.md` du projet hôte, déjà lus.
- X2 : les documents sources et leur `bounds.js`, déjà lus et exécutés avant d'écrire les contrôles propres à X2.
- X3 : les exemples publiés du projet hôte (25 mm de préparation, repos de 5 s, suite de 100 mm) et l'estimation de bruit de noirceur mesurée sur un scan de f76v (écart robuste 0,082).

Les copies gardent les chemins de travail d'origine et l'estimation de bruit telle qu'elle y figure, par fidélité aux octets et aux empreintes ci-dessus.

Chaque protocole nomme ces connaissances préalables. Les résultats postérieurs aux protocoles et non préinscrits sont marqués « exploratoire » dans les rapports (`explore.py` pour X3).
