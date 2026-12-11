# Seuil de bascule et incertitude

## Seuil en fréquence d’erreur du 20b

Comparer les configurations solo 20b et 120b, qui ont toutes deux un coût API complet. Faire varier la fréquence future d’erreur du 20b, notée p. Les autres hypothèses restent fixes : 0,50 USD par erreur, 0,10 USD par abstention, 0 abstention sur 20 pour les deux, et 2 erreurs sur 20 pour le 120b.

```text
0.000211933 + 0.50 × p = 0.000395392 + (2/20) × 0.50
p = (0.050395392 − 0.000211933) / 0.50
p = 0.100366918 = 10.0366918 %
```

Le 20b est moins cher sous **10,04 %**, le 120b au-dessus, avec égalité au seuil. Dans le lot de base, le 20b a 0 erreur sur 20. Faire varier seulement le coût unitaire d’erreur à fréquences observées fixes ne donnerait aucune bascule pour un coût d’erreur positif, car le 20b a à la fois un coût d’appel inférieur et moins d’erreurs.

## Wilson à 95 %

Pour 0 erreur sur 20, avec z = 1,96, appliquer le score de Wilson. Au point observé nul, le centre et la demi-largeur valent tous deux z² / (2 × (20 + z²)). L’intervalle est **[0 % ; 16,1130 %]**. Le dénominateur est le nombre de questions posées.

À la borne haute, la composante erreur est **0,1611301255 × 0,50 = 0,080565063 USD/question**. Le total 20b atteint **0,080776996 USD/question**, face à **0,050395392 USD/question** pour le 120b si sa fréquence est maintenue à 2 sur 20. **Le choix bascule dans ce stress test unilatéral.** C’est un signal pour limiter le 20b à un pilote contrôlé. Le 120b est lui-même incertain : 2 erreurs sur 20 donnent environ [2,8 % ; 30,1 %] sous Wilson. La comparaison unilatérale ne constitue pas un classement statistique.

## Limites

- Les vingt questions sont liées par les familles de filtres et la même base. Elles ne sont ni indépendantes ni tirées du trafic réel. Wilson quantifie la sensibilité dans le modèle binomial et ne garantit pas une couverture probabiliste sur ce banc.
- Les valeurs de référence existent sur ce banc. En production, une vérification métier indépendante sur échantillon demande du temps et peut partager des hypothèses avec les SQL générés.
- Les lignes de Ling proviennent d’un replay. Compteurs et coût natif appartiennent au run rejoué. Les hypothèses de capacité et de prix n’établissent pas de disponibilité future.
- Une seule observation par cellule pour la mesure de base. Le 20b obtient 18/20 en FULL-1, avec des erreurs d’âge. L’éligibilité du routage et sa validation sont calculées sur le même lot.
- Un accord peut porter sur une erreur partagée. C19 le démontre avec le quorum du jour. Le banc ne produit ni taux d’erreur général, ni classement permanent, ni garantie de fiabilité d’un quorum.

Reproduire le seuil, Wilson et le stress test depuis la racine avec `python td3/reproduce.py`. Voir le [tableau initial](configuration-comparison.csv), le [bilan TD1](../td1/five-model-summary-en.csv) et les [décisions par question](configuration-comparison-cases.csv).
