# Revue B → C — Recalcul du seuil

**Statut : réalisée le 11 décembre 2026.**

- **Relecteurs** : binôme B, Florent SEYDOUX, Paul CHARMOILLE et Roy WEHBE, avec l'assistance d'une IA (Claude Code) pour le script de recalcul et la rédaction.
- **Méthode** : recalcul indépendant par [`review_recompute.py`](review_recompute.py), qui relit les deux lignes seules
  depuis les traces. Sortie complète : [`review-recompute.txt`](review-recompute.txt), section « Review B ».

## Ce qui a été recalculé

**Seuil de bascule.** Les deux configurations sont le 20b seul et le 120b seul. Le nombre qui varie est la fréquence
d'erreur p du 20b ; le reste est fixe (0,50 USD par erreur, 0,10 USD par abstention, 0 abstention, 2 erreurs sur 20
pour le 120b).

```text
0,000211933 + 0,50 × p = 0,000395392 + (2/20) × 0,50 = 0,050395392
p = 0,050183459 / 0,50 = 0,100366918  →  10,04 %
```

C'est la même valeur que [`analysis.md`](analysis.md) et que la sortie de `python td3/reproduce.py`. Sous 10,04 %,
le 20b est moins cher ; au-dessus, c'est le 120b. Au point observé (0 sur 20), notre cas d'usage est du côté du 20b.

**Choix du nombre qui varie.** Nous avons vérifié l'argument de `analysis.md`. Si seul le coût d'une erreur E varie,
on a 0,000211933 + 0 × E contre 0,000395392 + 0,1 × E. Le 20b est moins cher pour tout E ≥ 0, donc il n'y a pas de
seuil en E. Prendre la fréquence d'erreur comme nombre qui varie est justifié, comme le prévoit l'énoncé.

**Intervalle de Wilson (z = 1,96, n = 20).**

| Faux sur 20 | Recalculé | Tableau du cours |
|---|---|---|
| 0 | 0,0 % à 16,1 % (borne haute 16,113013 %) | 0 % à 16,1 % |
| 1 | 0,9 % à 23,6 % | 0,9 % à 23,6 % |
| 2 | 2,8 % à 30,1 % | 2,8 % à 30,1 % |
| 3 | 5,2 % à 36,0 % | 5,2 % à 36,0 % |

**Décision relue à la borne haute.** 0,000211933 + 0,16113013 × 0,50 = **0,080776996 USD par question** pour le
20b, contre 0,050395392 pour le 120b. C'est la même valeur que l'analyse et la slide 3 : à la borne haute, le choix
bascule vers le 120b.

## Constats

1. **Seuil, intervalle et test à la borne haute exacts** (aucune correction). Aucun écart sur les quatre valeurs
   (p, borne de Wilson, total à la borne haute, total du 120b).
2. **Formule simplifiée vérifiée** (aucune correction). L'analyse affirme qu'à 0 erreur, le centre et la demi-largeur
   valent z² / (2 (n + z²)). Avec p = 0 dans la formule de Wilson : centre = (z²/2n) / (1 + z²/n) = z² / (2 (n + z²)),
   et demi-largeur = z × (z/2n) / (1 + z²/n), soit la même valeur. La borne basse vaut donc 0.
3. **Comparaison à un seul côté, à garder dans les phrases** (aucune correction). Le test à la borne haute fait varier
   le 20b et garde le 120b à son point observé, alors que l'intervalle du 120b (2 sur 20) va de 2,8 % à 30,1 %.
   `analysis.md` le dit (« ne constitue pas un classement statistique »). La slide 3 l'écrit en plus court (« with
   the 120B result held fixed ») ; cela suffit.

## Commits

- Avant la revue : `3436ddd` (travail du groupe tel que reçu, dossier réorganisé, fiches de revue vides).
- Après la revue : *hash à renseigner*.
