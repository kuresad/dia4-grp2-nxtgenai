# Cas modifié — Retrait du gpt-oss-120b

Le scénario remplace chaque appel 120b par un HTTP 404 avant toute réponse. Chaque 404 coûte 0 USD, reste une tentative et un échec d’accès, et ne fournit aucun token. Le [tableau recalculé](modified-case-table.csv) reprend les colonnes du [tableau initial](configuration-comparison.csv). Les deux quorums gardent le membre retiré et leur seuil k = 2 pour n = 3. Voir les [preuves question par question](modified-case-table-cases.csv).

| Configuration | Tentatives / échecs d’accès | Couverture | Justes / fausses / abstentions | Coût et explication |
|---|---|---|---|---|
| 20b seul | 21/1 → 21/1 | 20/20 → 20/20 | 20/0/0 → 20/0/0 | Inchangé, 0,00423866 USD API. Le retry C19 reste compté. |
| 120b seul | 20/0 → 20/20 | 20/20 → N/A (0/0) | 18/2/0 → 0/0/20 | Les tokens passent de 12 814/5 182 à 0/0. L’équivalent API passe de 0,00790784 à 0 USD, preuve HTTP 404. |
| Ling seul | 20/0 → 20/0 | 0/20 → 0/20 | 18/2/0 → 18/2/0 | Inchangé, total N/A et sous-total nul. Le replay reste identique. |
| Quorum TD2 | 65/5 → 65/25 | 40/60 → 20/40 | 16/0/4 → 10/0/10 | North et Qwen gardent les dix réponses des familles période et liste de produits. Six nouvelles abstentions (C02, C08, C09, C11, C16, C18). Total N/A, sous-total de 0,02901824 à 0,02111040 USD. |
| Quorum du jour | 61/1 → 61/21 | 40/60 → 20/40 | 19/1/0 → 18/0/2 | Ling et 20b divergent sur C18 et C19. C18 perd une bonne réponse, C19 perd un faux consensus. Total N/A, sous-total de 0,01214650 à 0,00423866 USD. |
| Routage TD2 | 21/1 → 21/1 | 10/20 → 10/20 | 20/0/0 → 20/0/0 | North répond aux dix questions de période/produits, le 20b aux dix autres. Le 120b était un repli pour l’âge, jamais sollicité sur ce lot. Total N/A, sous-total inchangé de 0,00270158 USD. |

Dans les deux quorums, les mêmes 12 814 tokens d’entrée et 5 182 de sortie du 120b disparaissent. La dépense réelle documentée reste nulle sous les hypothèses du rejeu. Le routage conserve les contrôles du tableau de bord et les replis éligibles de la [règle TD2](../td2/C-routing/routing-rule.md). Aucun refill, appel payant ni 404 n’est ajouté à cette ligne. Si le primaire échouait aussi, la règle garderait Qwen comme repli éligible sur l’âge à date après le refus du 120b, et l’âge à la commande irait en attente si possible ou en abstention. Ce double incident est hors scénario.

## Décision pour le même tableau de bord

Hypothèses constantes : 0,50 USD par erreur et 0,10 USD par abstention.

| Configuration | Erreurs | Abstentions | Appels API | Part erreurs | Part abstentions | Total USD/question |
|---|---:|---:|---:|---:|---:|---:|
| 20b seul | 0 sur 20 | 0 sur 20 | 0,000211933 | 0 | 0 | **0,000211933** |
| 120b seul | 0 sur 20 | 20 sur 20 | 0 | 0 | 0,100 | 0,100 |
| Ling seul | 2 sur 20 | 0 sur 20 | N/A | 0,050 | 0 | N/A |
| Quorum TD2 | 0 sur 20 | 10 sur 20 | N/A | 0 | 0,050 | N/A |
| Quorum du jour | 0 sur 20 | 2 sur 20 | N/A | 0 | 0,010 | N/A |
| Routage TD2 | 0 sur 20 | 0 sur 20 | N/A | 0 | 0 | N/A |

Le pilote **20b seul** reste recommandé avec les contrôles indépendants de population et de borne, la lecture seule et l’escalade décrits dans la [décision](decision.md). Le retrait coûte **0,000211933 − 0,000211933 = 0 USD/question** pour la recommandation. Les deux quorums perdent de la couverture de réponses malgré cette stabilité du choix. [Calculs source](decision-calculations.csv).
