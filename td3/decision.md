# Décision — Tableau de bord interne du chiffre d’affaires

Le tableau de bord sert à explorer les ventes de la boutique. Une valeur douteuse est signalée à l’analyste et peut attendre sa revue. Elle n’est pas publiée au client et ne déclenche aucun versement.

Nous posons **0,50 USD par erreur** (une minute de correction à 30 USD/h) et **0,10 USD par abstention** (douze secondes de tri ou de recherche d'une valeur de secours au même taux). Ce sont des hypothèses de travail sur le coût marginal moyen, sans mesure du temps de l’équipe. Les coûts fixes du tableau de bord et de ses contrôles sont hors calcul.

L’estimation utilise les appels à leur équivalent API HT. Pour chaque configuration, le total par question est le coût des appels divisé par vingt, plus la fréquence d’erreur multipliée par 0,50 USD, plus la fréquence d’abstention multipliée par 0,10 USD.

| Configuration | Erreurs | Abstentions | Appels API | Part erreurs | Part abstentions | Total USD/question |
|---|---:|---:|---:|---:|---:|---:|
| 20b seul | 0 sur 20 | 0 sur 20 | 0,000211933 | 0 | 0 | **0,000211933** |
| 120b seul | 2 sur 20 | 0 sur 20 | 0,000395392 | 0,050 | 0 | 0,050395392 |
| Ling seul | 2 sur 20 | 0 sur 20 | N/A | 0,050 | 0 | N/A |
| Quorum TD2 | 0 sur 20 | 4 sur 20 | N/A | 0 | 0,020 | N/A |
| Quorum du jour | 1 sur 20 | 0 sur 20 | N/A | 0,025 | 0 | N/A |
| Routage TD2 | 0 sur 20 | 0 sur 20 | N/A | 0 | 0 | N/A |

Sources : [tableau de référence](configuration-comparison.csv), [calculs par question](decision-calculations.csv).

**Choix au point observé : 20b seul pour un pilote interne.** Il a vingt réponses justes et le plus faible total chiffrable. Le routage atteint aussi vingt réponses justes. Son prix API total reste inconnu, ce qui empêche de classer ces deux options par coût API. La dépense historique du 20b est de 0 USD, distincte des 0,000211933 USD/question d’équivalent API.

**Contrôle du pilote :** exécution SQLite en lecture seule et résultat scalaire entier. Pour les questions d’âge, vérifier qu’un zéro est plausible via un comptage indépendant de la population filtrée. Pour les combinaisons, borner le montant par la même requête sans filtre d’âge. En cas d’échec, retenir la dernière valeur vérifiée ou s’abstenir et demander une revue. Une revue SQL indépendante sur échantillon peut relever les erreurs positives que ces garde-fous laissent passer. Le décompte de la ligne solo évalue les réponses historiques avant les contrôles du pilote.

En production, enregistrer les résultats des contrôles, erreurs d’accès, abstentions, prix et tokens par famille. Faire comparer un échantillon au SQL métier indépendant avant d’élargir le pilote. Voir la sensibilité du choix dans [l’analyse](analysis.md).
