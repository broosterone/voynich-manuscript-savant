Bonjour Alex,

Merci pour la publication et la reproductibilité de `voynich-research` (en particulier `IT2a-n.txt`, le bilan méthodologique contre les faux positifs et le suivi des pistes dans `docs/VEILLE_2026-12.md`).

En prolongeant deux pistes laissées ouvertes dans `docs/VEILLE_2026-12.md` (renforcement des témoins nuls au-delà du mélange de mots, et comparaison directe de générateurs et de chiffres sur 17 signatures hors-échantillon), nous avons compilé un dépôt externe reproductible (`ZL3b-n` + `IT2a-n`, GPU CUDA/PyTorch) à l'adresse [`JF10R/voynich`](https://github.com/JF10R/voynich/blob/648004d/docs/SYNTHESE_ENIGME.md).

**Aucun déchiffrement n'est revendiqué (`strict_gate_passes = 0`).** *(Note de transparence, selon la convention du dépôt : scripts, solveurs et rapports ont été produits avec l'assistance d'agents IA.)*

### Contribution de cette PR (additif uniquement dans `docs/VEILLE_2026-12.md`)

- Ajoute une entrée concise dans `## Travaux de 2025–2026 sur le Voynich` (sans toucher aux sections éditées par les PR ouvertes) et le lien dans `## Sources`, couvrant :
  - **Étalonnage anti-apophénie sur `40` traités historiques (`exp08b`, `exp11`)** : dans le crible `exp11` sur `25` langues, le meilleur score d'un Markov d'ordre 1 sur squelettes pelés (`NEG_CTRL_MARKOV_CORE = +0,121` bit/tok) dépasse le meilleur score de chaque flux Voynich ; dans le crible séparé de `40` traités (`exp08b`), ce témoin bat le Voynich sur chaque survivant ; sous contrainte marginale Sinkhorn + découpage lexical, un générateur sans message (`NEG_CTRL_G7_NULL`) produit un texte dont `58,81 %` des caractères sont couverts par des mots latins médiévaux (>= 4 lettres). Liens : [`exp08b_survivor_key_audit.py`](https://github.com/JF10R/voynich/blob/648004d/experiments/exp08b_survivor_key_audit.py) · [`exp11_gpu_highorder_cracker.py`](https://github.com/JF10R/voynich/blob/648004d/experiments/exp11_gpu_highorder_cracker.py).
  - **Transducteur asynchrone GPU super-unicité (`exp15`)** : combinant `Skip-PPMI` + Gromov-Wasserstein et EM recuit à 2 phases pour sauts de nuls et contractions 2-en-1 + Alberti à 4 registres + Volvelle à 17 phases ; perce `12/18` régimes plantés (jusqu'à `H = 16` homophones, `30 %` de nuls et `20 %` de contractions, `z = 19,8`), mais donne `0` candidat validé au-dessus de `NEG_CTRL_SKIP_MARKOV` en double validation `ZL3b` + `IT2a`. Lien : [`exp15_super_unicity_transducer.py`](https://github.com/JF10R/voynich/blob/648004d/experiments/exp15_super_unicity_transducer.py).
  - **Automate MDL à 6 couches, générateur `G9` sans langue & arbitrage causal `C1`–`C4` (`exp16`–`exp17`)** : sur `17` signatures hors-échantillon (`Currier B`), `G9_PseudoLing_HPYP_Automaton` (`11/17` union B, `2,45 σ`) rejoint `G8b` (`11–12/17`), tandis que les `4` axes causaux orthogonaux (continuité inter-lignes nulle et perte `~0,000` bit au mélange des lignes intra-paragraphe, `~90 %` de MI portée par les coutures, saut OOV `+0,32..+0,35` bit/car. sur hapax inédits et spectre `Skip-PPMI` : `57` (`ZL_B`) / `101` (`IT_B`) composantes sur `159` au-dessus du nul, `44–50` pour `G9`, `0` pour `H = 8..16`) écartent les chiffres homophoniques (`logBF = +4,19` sur `ZL_B`, `+5,61` sur `IT_B`) sans départager `G9` d'une table `24×24` sans langue (`+3,76`). Les automates ajustés au Voynich comptent `464–491` paramètres, celui ajusté à `G9` `538`. Liens : [`exp16_pseudo_linguistic_grammar_induction.py`](https://github.com/JF10R/voynich/blob/648004d/experiments/exp16_pseudo_linguistic_grammar_induction.py) · [`exp17_causal_bayes_discriminator.py`](https://github.com/JF10R/voynich/blob/648004d/experiments/exp17_causal_bayes_discriminator.py).

Aucun fichier existant hors `docs/VEILLE_2026-12.md` n'est modifié. Merci pour ton travail de référence !


*Modifié le 14 décembre 2026 après la revue Copilot : quatre formulations corrigées (couverture en caractères, crible de 25 langues, paramètres de `G9`, plafond de rang levé).*

