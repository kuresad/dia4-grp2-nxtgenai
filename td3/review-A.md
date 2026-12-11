# Revue A → B — Recalcul de la décision

**Statut : réalisée le 11 décembre 2026.**

- **Relecteurs** : binôme A, Jason ZOH et Yohan ALLOUCHE, avec l'assistance d'une IA (Claude Code) pour le script de recalcul et la rédaction.
- **Méthode** : recalcul indépendant par [`review_recompute.py`](review_recompute.py). Ce script n'importe pas
  `reproduce.py` : il relit les traces brutes, les prix du jour et les références, puis il compare ses chiffres aux
  CSV produits. Sortie complète : [`review-recompute.txt`](review-recompute.txt), section « Review A ».
  Commande depuis la racine : `python td3/review_recompute.py`.

## Ce qui a été recalculé

Pour les douze lignes de [`decision-calculations.csv`](decision-calculations.csv) (six configurations, deux scénarios),
nous avons recalculé : total par question = appels / 20 + (faux / 20) × 0,50 + (sans réponse / 20) × 0,10.

| Ligne vérifiée | Faux | Sans réponse | Appels / question | Total recalculé | Fichier du binôme B |
|---|---|---|---:|---:|---:|
| 20b seul, données du jour | 0 sur 20 | 0 sur 20 | 0,000211933 | 0,000211933 | 0,000211933 |
| 120b seul, données du jour | 2 sur 20 (C15, C19) | 0 sur 20 | 0,000395392 | 0,050395392 | 0,050395392 |
| Quorum TD2, données du jour | 0 sur 20 | 4 sur 20 | N/A | N/A (part abstentions 0,020) | N/A |
| 120b seul, retrait HTTP 404 | 0 sur 20 | 20 sur 20 | 0 | 0,100000000 | 0,100000000 |
| 20b seul, retrait HTTP 404 | 0 sur 20 | 0 sur 20 | 0,000211933 | 0,000211933 | 0,000211933 |

Les douze totaux sont identiques. Nous avons aussi relu les deux erreurs du 120b dans
[`td1/traces-td1-base.csv`](../td1/traces-td1-base.csv) : C15 vaut 68670 pour une référence de 168680, et C19 vaut 0
pour une référence de 1990. Le coût du retrait pour la recommandation vaut 0,000211933 − 0,000211933 = **0 USD par
question**, comme dans [`modified-case.md`](modified-case.md).

## Constats

1. **Tableau du binôme B incomplet et sans script** (corrigé). [`notes/resultats-binome-B.md`](notes/resultats-binome-B.md)
   cite la commande `python td3/resultats.py`, absente du dépôt, et sa ligne 6 (routage) reste « à compléter ».
   Ses lignes 1 à 5 donnent les mêmes résultats juste / faux / sans réponse que le tableau final.
   *Correction* : une note en tête du fichier renvoie à `reproduce.py` et à la ligne de routage du tableau (20 / 0 / 0).
   Le texte du binôme B est conservé.
2. **Décision cohérente avec les chiffres** (aucune correction). Seuls deux totaux sont chiffrables (20b et 120b). Le
   routage a les mêmes résultats que le 20b (20 / 0 / 0). Son sous-total connu par question, 0,0027015800 / 20 =
   0,000135, est plus bas, mais il couvre seulement 10 appels sur 20 (north-mini-code n'a pas de prix). Ce n'est pas un
   coût, donc le classement 20b contre routage reste ouvert. `decision.md` l'écrit. Le choix d'un modèle seul est
   permis pour un tableau de bord interne : le 20b est juste sur les vingt questions du lot de base, et les contrôles
   sont nommés.
3. **Point à défendre à l'oral** (aucune correction). Le 20b est 20/20 sur le lot de base mais 18/20 dans le run FULL-1
   (erreurs sur l'âge, C02 et C11). [`analysis.md`](analysis.md) le cite dans ses limites, et le contrôle « non vide »
   du pilote vise exactement ce type d'erreur (un 0 sur une population non vide).

## Commits

- Avant la revue : `3436ddd` (travail du groupe tel que reçu, dossier réorganisé, fiches de revue vides).
- Après la revue : *hash à renseigner* (cette fiche, `review_recompute.py`, note sur `resultats-binome-B.md`).
