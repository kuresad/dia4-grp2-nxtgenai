# Slide 3 — Preuve de chaque chiffre

Lancer `python td3/reproduce.py` depuis la racine du dépôt. Les lignes « baseline » de `decision-calculations.csv` et les résultats de sensibilité affichés à l'écran donnent les valeurs. Tous les montants sont en USD hors taxes.

| Chiffre sur la slide | Valeur et unité | Preuve et entrées |
|---|---|---|
| Coût d'une erreur | 0,50 $ par erreur | Une minute à 30 $/h (hypothèse), [hypothèses de la décision](decision.md). Utilisé par `ERROR_COST` dans [reproduce.py](reproduce.py). |
| Coût d'une abstention | 0,10 $ par abstention | Douze secondes à 30 $/h (hypothèse), [hypothèses de la décision](decision.md). Utilisé par `ABSTENTION_COST` dans [reproduce.py](reproduce.py). |
| Dépense réelle par question | 0 $ par question | [Ligne 20b du tableau des configurations](configuration-comparison.csv#L2). 21 tentatives pour C01–C20 dans le run B-1, dont le HTTP 429 de C19. Plan Groq Free utilisé le 21 octobre 2026, [preuve de coût du TD1](../td1/five-model-summary-en.csv#L3). |
| Équivalent API par question | 0,000211933 $ par question | [Décision 20b, scénario de base](decision-calculations.csv#L2). Dans la [trace du lot de base](../td1/traces-td1-base.csv), filtrer `model_requested=openai/gpt-oss-20b`, `run_id=B-1`, C01–C20. Les 20 lignes HTTP 200 totalisent 12 814 tokens d'entrée et 5 723 de sortie ; C19 a en plus un HTTP 429 à coût nul. Multiplier par 0,17 $ et 0,36 $ par million, [prix Groq Developer du 2 décembre 2026](day-prices.csv#L3). Total 0,00423866 $ avant division par 20. Les deux pénalités (erreurs, abstentions) sont nulles. |
| Erreurs du 20B | 0 sur 20 | [Lignes par question du 20b](configuration-comparison-cases.csv#L2), C01–C20, comparées aux [références du TD1](../td1/reference-td1.csv). |
| Abstentions du 20B | 0 sur 20 | [Mêmes lignes](configuration-comparison-cases.csv#L2), C01–C20, y compris le retry réussi de C19. |
| Taille du lot | 20 questions | C01–C20 dans le [fichier de références](../td1/reference-td1.csv). |
| Seuil de bascule face au 120B | 10,04 % | [Équation de l'analyse](analysis.md#seuil-en-fréquence-derreur-du-20b), calculée par la commande ci-dessus à partir du coût d'appel du 20b, du total du 120b et de 0,50 $ par erreur. |
| Niveau de confiance de Wilson | 95 % | [Calcul de Wilson](analysis.md#wilson-à-95), z = 1,96 dans [reproduce.py](reproduce.py). |
| Intervalle de Wilson | de 0 à 16,11 % | Même commande, 0 réponse fausse sur 20 pour le 20b. Borne haute non arrondie : 16,11301255 %. |
| 20B à la borne haute | 0,080777 $ par question | Même commande : 0,000211933 $ d'appels API plus 0,080565063 $ de coût d'erreur attendu à la borne haute de Wilson. Les abstentions restent à zéro. |
| 120B à son point observé | 0,050395 $ par question | [Décision 120b, scénario de base](decision-calculations.csv#L3). La [trace du lot de base](../td1/traces-td1-base.csv), `model_requested=openai/gpt-oss-120b`, run A-jason-1, C01–C20, donne 12 814 tokens d'entrée et 5 182 de sortie. À [0,33 $ / 0,71 $ par million, 2 décembre 2026](day-prices.csv#L2), les appels coûtent 0,000395392 $ par question. Ajouter (2/20) × 0,50 $ pour les valeurs fausses de C15 et C19. |
| Choix à la borne haute | Bascule vers le 120B | Comparer les deux lignes précédentes : 0,080777 $ (20B à la borne haute) > 0,050395 $ (120B à son point observé), [analyse](analysis.md#wilson-à-95). |

Contrôle par un autre binôme : trois liens suivis (`day-prices.csv#L3`, `decision-calculations.csv#L3`, `../td1/five-model-summary-en.csv#L3`), chacun mène à la valeur affichée. Détail dans la [revue C](review-C.md#trois-liens-de-la-slide-3-suivis-étape-6).
