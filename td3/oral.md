# Préparation de l'oral — TD3

L'oral est une discussion de 5 à 7 minutes, sans assistant IA ni messagerie. Il porte sur les trois cours et les
trois TD (TD 1, TD 2, TD 3), et l'enseignant pose chaque question à un membre nommé. D'après l'énoncé, l'oral se
déroule **en anglais** : cette fiche est en français pour la préparation. Quatre sujets : le but du projet, les
résultats réellement observés, qui a fait quoi et ce qui a été vérifié, et le contrôle en production. Chaque membre
doit pouvoir expliquer n'importe quel chiffre du tableau.

**Introduction (environ 30 secondes).** « Nous avons rejoué les appels de notre lot de base et les traces du modèle du jour sur vingt questions de chiffre d'affaires. Nous avons comparé la justesse, les échecs d'accès et les coûts, puis refait la comparaison après le retrait du modèle 120B. Pour un tableau de bord interne, nos résultats justifient un pilote limité du 20B avec des contrôles déterministes. »

## 1. Le but du projet

| Question probable | Réponse proposée |
|---|---|
| De quoi parle le projet ? | « De text-to-SQL sur la base d'une boutique : un modèle écrit une requête SQL en lecture seule pour une question de chiffre d'affaires, et nous comparons la valeur obtenue à une référence. Sur les trois séances, nous avons mesuré cinq modèles (TD 1), nous les avons combinés par vote et par routage (TD 2), puis nous avons chiffré chaque configuration et choisi l'une d'elles pour un cas d'usage nommé (TD 3). » |
| Pourquoi ne pas prendre simplement le modèle le plus puissant ? | « Parce que la décision dépend du coût d'une erreur. Pour un tableau de bord interne, nous avons fixé 0,50 $ par erreur et 0,10 $ par abstention ; pour un chiffre montré au client ou un montant versé, un quorum ou un contrôle déterministe est obligatoire. » |

## 2. Les résultats réellement observés

| Question probable | Réponse proposée |
|---|---|
| TD 1 : quels scores pour les cinq modèles ? | « Sur le lot de base, vingt questions chacun : gpt-oss-20b 20/20, gpt-oss-120b 18/20, qwen3.8-27b 16/20, dots-3-note 14/20, north-mini-code 10/20. Presque tous les échecs portent sur les filtres d'âge des clients. C'est un lot de vingt questions, pas un taux d'erreur général ni un classement. » |
| TD 1 : les résultats sont-ils stables ? | « Non. Avec le même prompt et une température de 0, le 20B a fait 18/20 dans le run FULL-1, avec des erreurs sur C02 et C11. Qwen varie de 13 à 16 sur 20 selon ses cinq runs. C'est pour cela que nous gardons un run désigné par modèle et que nous étiquetons les répétitions. » |
| TD 2 : que donne le quorum 2 sur 3 ? | « Sur le lot de base : 16 réponses par consensus, 0 fausse, 4 abstentions. Une abstention n'est pas une erreur détectée : elle signifie seulement qu'aucune valeur n'a atteint k = 2 votes. Et k est le seuil, pas le nombre de votes obtenus. » |
| TD 2 : un quorum s'est-il déjà accordé sur une valeur fausse ? | « Oui. Notre recherche systématique montre que le panel fixe renvoie 0 sur C09 dans 12 des 40 combinaisons d'un run par membre. Dans FULL-1, gpt-oss-20b et north-mini-code ont tous deux renvoyé 0 sur C02, avec deux erreurs de SQL différentes qui sélectionnent chacune un ensemble vide. » |
| TD 2 : quelle est votre règle de routage ? | « Un modèle est éligible sur une famille de questions seulement s'il a été juste sur toutes les questions de cette famille dans le lot de base. La route incluse éligible la moins chère passe en premier : north-mini-code pour les périodes et les listes de produits, gpt-oss-20b pour l'âge et les combinaisons. Le contrôle dépend de l'usage. Un modèle qui a échoué sur une famille n'est jamais un repli. » |
| Pourquoi avoir utilisé le lot de base ? | « Il contient un run désigné par modèle. Les six retries appartiennent à ces runs. Les autres runs sont des observations séparées : par exemple, le 20B est juste sur les vingt questions du lot de base et en rate deux dans FULL-1. » |
| Pourquoi la dépense réelle peut-elle être nulle alors que l'équivalent API est positif ? | « Les appels ont utilisé la capacité incluse du plan Groq Free. L'équivalent API applique les prix Developer datés aux tokens du même modèle. Ling n'a pas de route payante documentée pour ce modèle exact, donc son équivalent API n'est pas disponible (N/A). » |
| Montrez le calcul d'un appel. | « Pour C01, le 20B a utilisé 638 tokens d'entrée et 144 de sortie. À 0,17 $ et 0,36 $ par million de tokens, l'équivalent vaut 0,00016030 $. Le README pointe vers les deux entrées. » |
| Que signifie 40 sur 60 pour le quorum du jour ? | « Quarante tentatives réussies ont un prix daté utilisable. Les vingt réponses de Ling ont des compteurs de tokens mais pas de prix équivalent documenté. Le retry ajoute une tentative mais aucun usage connu. » |
| Où le consensus a-t-il échoué ? | « Sur C19, le 120B et Ling ont tous deux voté zéro. Le 20B et la référence donnent 1 990 centimes. Un comptage en lecture seule avec vérification des montants positifs trouve une ligne de commande qui correspond, donc zéro ne peut pas être publié. » |
| Que change le retour HTTP 404 du 120B ? | « Chaque requête au 120B compte comme une tentative refusée, à coût nul et sans tokens. Les deux panels ont toujours besoin de deux votes. Le panel du TD2 passe de seize à dix réponses justes. Le panel du jour passe de dix-neuf justes et une fausse à dix-huit justes et deux abstentions. Le routage du tableau de bord n'a jamais eu besoin de son repli 120B. » |
| Pourquoi un seul modèle pour le tableau de bord ? | « Notre run du 20B a donné vingt réponses justes, pour un équivalent API de 0,000211933 $ par question. Nous le limitons à un usage interne, nous appliquons des contrôles SQL, et nous faisons relire un échantillon des réponses positives, car les contrôles peuvent laisser passer certaines erreurs. » |
| Zéro erreur observée veut-il dire zéro risque en production ? | « Non. Nous écrivons "de 0 à 16,1 %", pas "aucune erreur" : la borne haute de Wilson à 95 % vaut 16,11 %. Elle dépasse le seuil de bascule de 10,04 %, le 120B étant gardé à son point observé. Dans ce test, le 20B coûte environ 0,080777 $ par question contre 0,050395 $ pour le 120B : le choix bascule. Le petit nombre de questions, liées entre elles, limite aussi ce qu'on peut généraliser. » |

## 3. Qui a fait quoi, et ce qui a été vérifié

| Binôme | Membres | Étape du TD 3 | Revue |
|---|---|---|---|
| A — appels et coûts | Jason ZOH, Yohan ALLOUCHE | tableau des configurations, prix du jour, calcul à la main | [review-A.md](review-A.md) : recalcul de la décision de B |
| B — résultats et décision | Florent SEYDOUX, Paul CHARMOILLE, Roy WEHBE | juste / faux / sans réponse, cas d'usage, décision, slides | [review-B.md](review-B.md) : recalcul du seuil et de Wilson de C |
| C — seuil et limites | Thomas ANQUETIN, Kuresa RAMEN, Enzo SIERRA-GUISSET | seuil de bascule, intervalle, limites, preuves de la slide 3 | [review-C.md](review-C.md) : recalcul de la ligne de coût 20b de A, trois liens de la slide suivis |

| Question probable | Réponse proposée |
|---|---|
| Qui a vérifié quoi ? | Chaque membre cite l'étape de son binôme, ouvre une preuve primaire (une ligne de trace, une ligne de prix, une revue) et décrit une vérification avec son résultat. Exemple : « `python td3/review_recompute.py` recalcule les deux tableaux à partir des traces brutes, sans le script principal, et trouve 0 écart ; il vérifie aussi que la ligne de routage correspond à `choose()` de notre code du TD 2 sur 20 questions sur 20. » |
| Qu'ont trouvé et corrigé les revues ? | « La commande du README ne tournait pas tant que les fichiers étaient dans `td3/td3/` ; le tableau ne suivait pas le modèle du cours ; la note de travail du binôme B citait un script absent du dépôt. Les trois points sont corrigés, avec les commits avant et après la revue notés dans les fiches. La preuve du plan Groq Free reste fragile et figure dans les limites. » |

## 4. Le contrôle en production, sans valeur de référence

| Question probable | Réponse proposée |
|---|---|
| Comment surveiller sans vérité terrain pour chaque requête ? | « Chaque semaine, tirer au hasard des questions du trafic réel, pas des questions choisies par l'équipe, et faire vérifier chaque réponse tirée par une requête exacte ou par une personne. Compter les réponses fausses séparément pour chaque version de modèle : une nouvelle version repart de zéro. Publier le taux d'erreur mesuré avec son intervalle à 95 %, et revenir au quorum ou au contrôle par référence si la borne haute dépasse notre seuil de bascule de 10 %. » |
| Que journalisez-vous à chaque appel ? | « En un seul point, pour chaque appel : le modèle et sa version, le statut HTTP, les tokens, la latence, la valeur, le résultat des contrôles (population non vide, borne haute) et le sort de la réponse (publiée, abstention ou envoyée à un analyste). Les échecs d'accès, les abstentions et les contrôles échoués sont comptés par famille de questions. » |

Garder ouverts le [tableau des six configurations](configuration-comparison.csv), les [preuves par question](configuration-comparison-cases.csv), le [cas du retrait](modified-case-table.csv), les [preuves de la slide](slide3-sources.md), les [traces du TD 1](../td1/traces-td1-base.csv) et le [vote du TD 2](../td2/A-quorum/results/vote-base.md). S'entraîner à aller directement à C19, aux lignes de prix et aux revues.
