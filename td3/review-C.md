# Revue C → A — Recalcul d'une ligne de coût

**Statut : réalisée le 11 décembre 2026.**

- **Relecteurs** : binôme C, Thomas ANQUETIN, Kuresa RAMEN et Enzo SIERRA-GUISSET, avec l'assistance d'une IA (Claude Code) pour le script de recalcul et la rédaction.
- **Méthode** : recalcul indépendant par [`review_recompute.py`](review_recompute.py), puis comparaison champ par
  champ avec les deux tableaux. Sortie complète : [`review-recompute.txt`](review-recompute.txt), sections
  « Review C », « Routing line » et les deux tableaux.

## Ligne recalculée : 20b seul (run B-1)

| Champ | Recalculé depuis `td1/traces-td1-base.csv` | `configuration-comparison.csv` |
|---|---|---|
| attempts / access_failures | 21 / 1 (C19, HTTP 429, sans tokens) | 21 / 1 |
| known_usage / costed | 20 / 20 | 20 / 20 |
| tokens entrée / sortie | 12 814 / 5 723 | 12 814 / 5 723 |
| équivalent API | (12 814 × 0,17 + 5 723 × 0,36) / 10⁶ = 0,00423866 USD | 0,0042386600 |
| par question | 0,00423866 / 20 = 0,000211933 USD | 0,0002119330 |
| prix | 0,17 / 0,36, Groq Developer, 2026-12-02 ([ligne 3](day-prices.csv#L3)) | idem |

Le calcul à la main du [README](README.md) a aussi été refait : pour C01, (638 × 0,17 + 144 × 0,36) / 10⁶ =
0,0001603 USD. Les 56 tokens de raisonnement sont déjà dans les 144 de sortie.

Au-delà de cette ligne, le script recalcule les **six lignes des deux tableaux** (tentatives, échecs, couverture,
tokens, coût ou N/A et sous-total, juste / faux / sans réponse). Il trouve **0 écart** avec
`configuration-comparison.csv` et 0 avec `modified-case-table.csv`.

## Trois liens de la slide 3 suivis (étape 6)

| Lien de [`slide3-sources.md`](slide3-sources.md) | Valeur attendue | Valeur trouvée |
|---|---|---|
| [`day-prices.csv#L3`](day-prices.csv#L3) | 0,17 / 0,36 USD, 2 Dec 2026 | `openai/gpt-oss-20b,Groq Developer,0.17,0.36,2026-12-02` ✓ |
| [`decision-calculations.csv#L3`](decision-calculations.csv#L3) | 120b, 0,050395 USD par question | `baseline,120b solo,2 of 20,…,0.0503953920` ✓ |
| [`../td1/five-model-summary-en.csv#L3`](../td1/five-model-summary-en.csv#L3) | plan Groq Free du run B-1 | ligne `openai/gpt-oss-20b`, « Groq Free plan, personal key of the operator; 0 USD native cost » ✓ |

## Constats

1. **La commande du README ne pouvait pas tourner** (corrigé). Les fichiers étaient dans `td3/td3/`. Or
   `reproduce.py` calcule la racine comme `HERE.parent`, ce qui donnait `td3/`, et cherchait donc `td3/td2/common.py`,
   qui n'existe pas. *Correction* : le contenu de `td3/td3/` est remonté dans `td3/`, et les cinq fichiers du jour en
   double, identiques à l'octet, sont supprimés. `python td3/reproduce.py` tourne depuis la racine, et ses cinq
   sorties sont identiques à l'octet à celles reçues.
2. **Ligne de routage écrite à la main dans `reproduce.py`** (vérifié, pas de modification). Le dictionnaire `ROUTES`
   recopie la règle au lieu d'appeler le code du TD 2. Le recalcul appelle `choose()` de
   [`atelier-routage-grp2.py`](../td2/C-routing/atelier-routage-grp2.py) (usage tableau de bord, toutes les routes
   disponibles). Il obtient le **même modèle sur 20 questions sur 20** : north-mini-code pour période et liste de
   produits, gpt-oss-20b pour les trois familles d'âge et de combinaisons. Avec le 120b retiré, il ne change de modèle
   sur aucune question. La règle écrite, le code et la ligne 6 concordent donc. `review_recompute.py` refait ce
   contrôle à chaque exécution.
3. **Preuve de la dépense réelle Groq fragile** (non corrigé, décision du groupe). `cost_native` est vide sur les
   lignes Groq. Le 0 USD repose sur la mention « Groq Free plan » de
   [`five-model-summary-en.csv`](../td1/five-model-summary-en.csv) : c'est notre propre déclaration, pas une capture
   datée du compte, et le README racine dit que la sortie de `check_access.py` est restée sur les machines. L'énoncé
   n'accepte 0 qu'« avec la preuve du plan gratuit, sa source et sa date », sinon N/A. Soit un membre ajoute une
   preuve datée sans secret (capture de l'offre du compte, clé masquée), soit on passe `actual_spend_usd_ex_tax` à N/A
   pour les lignes Groq.
4. **Tableau différent du modèle `configuration-comparison-en.csv`** (corrigé). Le modèle du site du cours
   (`students/templates/`, page « Files ») n'était pas dans le dépôt. Une fois téléchargé, il montrait trois colonnes
   manquantes dans nos deux tableaux (`case_ids`, `questions_submitted`, `elapsed_seconds`) et un ordre différent.
   *Correction* : le modèle est copié tel quel dans [`configuration-comparison-en.csv`](configuration-comparison-en.csv).
   `reproduce.py` écrit maintenant les deux tableaux dans son ordre exact, puis `coverage` en dernière colonne,
   puisque l'énoncé la demande sur chaque ligne. Le script s'arrête si l'en-tête diffère du modèle.
   `elapsed_seconds` est la somme des `latency_ms` des tentatives lues. Elle vaut N/A dans le cas modifié dès qu'une
   ligne contient un refus HTTP 404 simulé, qui n'a pas de latence mesurée. Le recalcul indépendant confirme l'ordre
   des colonnes et 0 écart sur les deux tableaux.

## Commits

- Avant la revue : `3436ddd` (travail du groupe tel que reçu, dossier réorganisé, fiches de revue vides).
- Après la revue : `bf97037`.
