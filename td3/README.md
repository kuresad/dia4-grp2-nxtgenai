# TD 3 — Quantifier et décider

Groupe 2 · Trustworthy Generative AI · séance du 11 décembre 2026.

Depuis la racine, avec Python 3 (bibliothèque standard uniquement) :

```bash
python td3/reproduce.py
```

Le calcul lit uniquement les fichiers locaux. Il recrée les deux tableaux, leurs décisions par question et les calculs économiques. Aucun appel de modèle, clé ou téléchargement nécessaire.

Recalcul indépendant des revues croisées (n'importe pas `reproduce.py`, compare ses chiffres aux CSV) :

```bash
python td3/review_recompute.py > td3/review-recompute.txt
```

| Livrable | Fichier |
|---|---|
| Données fournies | [Prix du jour](day-prices.csv), [traces du modèle du jour](traces-day-model.csv), [consigne HTTP 404](modified-case-en.md) |
| Six configurations et preuves par question | [Tableau](configuration-comparison.csv), [détail](configuration-comparison-cases.csv) ; colonnes dans l'ordre du [modèle du cours](configuration-comparison-en.csv) ([source](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/templates/configuration-comparison-en.csv)), plus `coverage` |
| Décision et analyse | [Décision](decision.md), [analyse](analysis.md), [calculs par question](decision-calculations.csv) |
| Retrait du 120b | [Explication](modified-case.md), [tableau](modified-case-table.csv), [détail](modified-case-table-cases.csv) |
| Oral | [Trois slides en français](slides.html), [preuves des chiffres](slide3-sources.md), [préparation de l’oral, en français ; oral en anglais](oral.md) |
| Revues croisées | [A → B](review-A.md), [B → C](review-B.md), [C → A](review-C.md) ; recalcul [review_recompute.py](review_recompute.py) → [review-recompute.txt](review-recompute.txt) |
| Notes de travail | [Résultats juste / faux du binôme B](notes/resultats-binome-B.md) (remplacés par le tableau) |
| Page des fichiers du jour | [Copie HTML du 11/12/2026](<TD 3 - Files of the day, 11_12_2026.html>) |
| Rapport de séance | [reports/td3.md](../reports/td3.md) (**à écrire**) |

## Calcul manuel d’un appel

C01, `groq:openai/gpt-oss-20b`, B-1, 21 octobre 2026 à 14:14:04 UTC, HTTP 200 ([trace du lot de base](../td1/traces-td1-base.csv), cellule `groq:openai/gpt-oss-20b:C01`). Avec 638 tokens d’entrée et 144 de sortie, aux prix Groq Developer du 2 décembre 2026, 0,17 et 0,36 USD par million ([ligne 3 des prix](day-prices.csv#L3)), l’équivalent API vaut **(638 × 0,17 + 144 × 0,36) / 1 000 000 = 0,00016030 USD HT**. Les tokens de raisonnement sont compris dans les tokens de sortie. La dépense réelle est **0 USD**, d’après la preuve du plan Groq Free utilisée pour le run B-1 dans le [bilan TD1](../td1/five-model-summary-en.csv#L3).

## Périmètre et comptage

- Le lot de base contient 100 cellules en 106 tentatives. La dernière tentative de chaque cellule fournit la valeur, et toutes les tentatives de la cellule alimentent le coût. C19 a un retry pour 20b, C16 à C20 en ont un chacun pour Qwen. Le fichier multi-runs n’entre pas dans le calcul.
- Les vingt traces de Ling sont un replay. L’étiquette du tableau indique l’origine des traces utilisées. Les appels HTTP 404 du scénario sont simulés. Le coût natif des réponses est historique, y compris au sein des simulations de configurations composites.
- La couverture divise les tentatives chiffrables par les tentatives à usage connu. Le sous-total additionne les appels chiffrables quand le total est N/A. Une couverture de 0/20 et un sous-total nul peuvent coexister avec un total inconnu. Avec zéro tentative à usage connu, la couverture est N/A.
- Un refus HTTP établi compte comme tentative et échec d’accès, avec coût nul et sans compteur de tokens. Une réponse HTTP 200 erronée ou inutilisable reste dans la comptabilité. Les dollars du scénario économique utilisent l’équivalent API divisé par vingt questions, quel que soit le nombre de réponses.
- La ligne de routage rejoue la politique **tableau de bord interne** de TD2. La capacité incluse et le succès final des retries observés sont supposés disponibles, hormis le retrait explicite. Les contrôles d’âge et de borne restent actifs. L’éligibilité est apprise sur ce lot, ce qui favorise le routage dans cette comparaison.

## Participants et assistance IA

- Binôme A (appels et coûts) : Jason ZOH, Yohan ALLOUCHE.
- Binôme B (résultats et décision) : Florent SEYDOUX, Paul CHARMOILLE, Roy WEHBE.
- Binôme C (seuil, incertitude, limites) : Thomas ANQUETIN, Kuresa RAMEN, Enzo SIERRA-GUISSET.

Les huit membres ont participé au TD 3 et aux revues croisées. Une IA (Claude Code) a assisté le groupe pour la
réorganisation du dossier, le script de recalcul [`review_recompute.py`](review_recompute.py) et la rédaction des
revues. Chaque chiffre reste vérifiable depuis la racine par les deux commandes ci-dessus.

Énoncé suivi : [TD 3 — Quantifying and deciding](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td3-en.html).
