# Résultats juste / faux / sans réponse (binôme B → binôme A)

> **Note de la revue A (11/12/2026).** Document de travail du binôme B, conservé tel quel. Le script
> `td3/resultats.py` cité en bas n'est pas dans le dépôt : les résultats de référence sont produits par
> `python td3/reproduce.py` dans [`../configuration-comparison.csv`](../configuration-comparison.csv). Les lignes
> 1 à 5 ci-dessous y sont identiques ; la ligne 6 (routage TD 2) y vaut 20 justes, 0 faux, 0 sans réponse.
> Voir [`../review-A.md`](../review-A.md).

Lot de base du TD 1 (`in_base_batch = yes`) + 20 lignes du modèle du jour (`replay`).
Référence : `reference-td1.csv`. Pour une question, la réponse retenue est celle de la dernière tentative.

| # | Configuration | Panel | Seuil | Juste | Faux | Sans réponse | Total |
|---|---|---|---|---:|---:|---:|---:|
| 1 | gpt-oss-20b seul | openai/gpt-oss-20b | 1 sur 1 | 20 | 0 | 0 | 20 |
| 2 | gpt-oss-120b seul | openai/gpt-oss-120b | 1 sur 1 | 18 | 2 | 0 | 20 |
| 3 | Modèle du jour seul | inclusionai/ling-3.0-flash-sante:free | 1 sur 1 | 18 | 2 | 0 | 20 |
| 4 | Quorum TD 2 | 120b, north-mini-code:free, qwen3.8-27b | 2 sur 3 | 16 | 0 | 4 | 20 |
| 5 | Quorum du jour | 120b, 20b, ling-3.0-flash-sante:free | 2 sur 3 | 19 | 1 | 0 | 20 |
| 6 | Règle de routage TD 2 | à compléter | | | | | 20 |

## Détail par question

J = juste, F = faux, – = sans réponse

| Config | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 | C09 | C10 | C11 | C12 | C13 | C14 | C15 | C16 | C17 | C18 | C19 | C20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J |
| 2 | J | J | J | J | J | J | J | J | J | J | J | J | J | J | **F** | J | J | J | **F** | J |
| 3 | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | **F** | **F** | J |
| 4 | J | J | J | J | J | J | J | J | J | – | J | J | J | J | – | J | – | J | – | J |
| 5 | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | J | **F** | J |

## Points à signaler

- **Consensus faux, ligne 5, C19** : 120b et le modèle du jour renvoient tous les deux **0**, 20b renvoie 1990 (la bonne valeur). Le vote retient 0, qui est faux. C'est encore une question avec filtre d'âge où la somme vaut 0 parce que le filtre ne garde aucune ligne : le même piège qu'au TD 2.
- **Ligne 4, abstentions** sur C10, C15, C17, C19 : les trois modèles donnent trois valeurs différentes. Ce sont toutes des questions avec filtre d'âge.
- **Ligne 4** : north-mini se trompe sur 10 questions sur 20, mais le quorum ne livre aucune réponse fausse (0 sur 20).
- **Tentatives refusées (429), à compter dans `attempts` (binôme A)** : 20b sur C19 (1 refus) ; qwen sur C16, C17, C18, C19, C20 (5 refus). Pour ces questions, la deuxième tentative a répondu.

Commande : `python td3/resultats.py traces-td1.csv td3/traces-day-model.csv reference-td1.csv`
