# Points attendus : loi de Poisson ou xG arrondis ?

Deux façons de transformer les xG (expected goals) d'un match en points attendus, comparées au vrai classement sur
**10 734 matchs** des 5 grands championnats (Premier League, LaLiga, Serie A, Bundesliga, Ligue 1), de 2020-21 à 2025-26.

- **xG arrondis** : les xG des deux équipes arrondis à l'entier le plus proche, comme un score ; plus de buts = 3 points, égalité = 1.
- **Loi de Poisson** : les xG d'une équipe sont la moyenne de ses buts ; P(k buts) = e^(−xG) × xG^k / k!. On croise
  les deux équipes (scores de 0-0 à 10-10, buts indépendants), puis points attendus (xPts) = 3 × P(victoire) + P(nul).

Page interactive : [data-workers.com/projet/points-attendus](https://www.data-workers.com/projet/points-attendus/) ([English](https://www.data-workers.com/en/projet/points-attendus/)).
Article de blog : [Ton équipe a-t-elle eu de la chance ? La bonne façon de compter les points attendus](https://www.data-workers.com/article.html?p=points-attendus-poisson-ou-xg-arrondis) ([English](https://www.data-workers.com/en/article.html?p=points-attendus-poisson-ou-xg-arrondis)).

## Résultats : Ligue 1, 3 dernières saisons (2023-24 à 2025-26)

Ce dépôt publie les résultats de la Ligue 1 sur ses 3 dernières saisons terminées ([rendus/ligue1_3_saisons/](rendus/ligue1_3_saisons/) : le classement de chaque saison avec les points réels, les points attendus des deux méthodes et les rangs). La page du site couvre les 5 championnats depuis 2020-21.

918 matchs, 54 équipes-saisons. xG arrondis : à l'entier le plus proche.

| | Réel | Poisson | xG arrondis |
|---|---|---|---|
| Points par match | 1.381 | 1.388 | 1.341 |
| Matchs nuls | 23.7% | 22.3% | 31.8% |
| Écart moyen avec les points réels, sur une saison | – | 5.8 | 6.3 |
| Corrélation avec le vrai classement | – | 0.925 | 0.908 |
| Points attendus / réels | – | 1.005 | 0.971 |
| Prédire la 2de moitié de saison (corrélation ; points réels : 0.673) | – | 0.695 | 0.663 |

Par saison (écart moyen sur une saison, Poisson / xG arrondis ; corrélation avec le vrai classement) :

- 2023-2024 : 5.6 / 6.2 ; 0.915 / 0.890
- 2024-2025 : 5.8 / 7.6 ; 0.896 / 0.928
- 2025-2026 : 6.1 / 5.2 ; 0.965 / 0.906

Sur les 5 championnats (2020-21 à 2025-26), l'écart de points sur une saison est presque une égalité (7,0 points avec Poisson, 7,1 avec les xG arrondis), mais Poisson classe mieux les équipes dans chaque saison et dans 4 championnats sur 5 (égalité en Premier League), voit les nuls (23,4 % contre 34,3 % ; 25,4 % en vrai) et prédit mieux la seconde moitié de saison (0,73 contre 0,70 ; vrais points : 0,69).

## Les xG avant 2024-25 : notre modèle (XGBoost)

La base n'a les xG FotMob que depuis 2024-25. Pour 2020-21 à 2023-24, les xG viennent d'un modèle maison
([analyse/compare_contraintes.py](analyse/compare_contraintes.py), version « libre » de la méthode « moyenne » de [analyse/compare_xg.py](analyse/compare_xg.py)) : du gradient boosting XGBoost sur des
caractéristiques stables d'une saison à l'autre (distance, angle de tir, écarts au but, tête, corner, coup franc direct,
autre coup de pied arrêté, touche), sans contraintes de sens : imposer « plus loin = moins dangereux » rendait le modèle
moins précis tir par tir sans changer les points attendus ([rendus/comparaison_contraintes.md](rendus/comparaison_contraintes.md)). Les penaltys valent le taux de réussite des saisons d'entraînement. Les étiquettes « occasion franche » et
« contre-attaque » sont écartées : leur saisie change avec les saisons.

Pour estimer une saison S, on la met de côté. Pour chacune des 6 autres saisons T, un modèle est entraîné sur les
5 saisons restantes (ni S ni T), T servant à arrêter l'entraînement au bon moment ; les xG de S sont la moyenne des
6 modèles. Aucun modèle n'a vu les buts de S. 42 modèles au total.

Quatre méthodes ont été comparées ([rendus/comparaison_xg.md](rendus/comparaison_xg.md),
[rendus/comparaison_fotmob.md](rendus/comparaison_fotmob.md)) : régression logistique entraînée sur 2024-25, XGBoost
une saison laissée de côté, XGBoost « moyenne », XGBoost avec bagging. Les trois XGBoost font mieux que la logistique
(AUC 0,800 contre 0,786 sur toutes les saisons) et sont à égalité entre eux. FotMob reste meilleur tir par tir
(AUC 0,813 contre 0,794 sur 2025-26) ; sur une saison, les points attendus de nos xG et de FotMob ont une corrélation
de 0,98 (1,6 point d'écart, 0,9 place).

## Refaire l'étude

```bash
cd analyse
# 1. exports depuis la base foot (voir export.sql) -> data/tirs.csv, data/equipes_matchs.csv, data/logos_equipes.csv
python3 xg_modele.py        # régression logistique (comparaison) -> data/tirs_xg.csv, data/equipes_matchs_xg.csv
../.venv/bin/python compare_xg.py     # 4 méthodes d'xG (XGBoost) -> data/tirs_xg4.csv, ../rendus/comparaison_xg.md
../.venv/bin/python compare_ref.py     # face aux xG FotMob et aux vrais résultats -> ../rendus/comparaison_fotmob.md
../.venv/bin/python compare_contraintes.py  # avec ou sans contraintes de sens -> ../rendus/comparaison_contraintes.md
../.venv/bin/python adopte_xgboost.py  # retient XGBoost « moyenne », version libre -> data/equipes_matchs_xg.csv, ../rendus/validation.json
python3 analyse_toutes.py   # les deux méthodes, toutes les saisons -> ../rendus/ (page) et ../rendus/ligue1_3_saisons/ (ce dépôt)
python3 build_page.py       # page autonome + logos (DW_SITE = dossier du site data-workers.com)
python3 build_page_enligne.py   # la page au format du site en ligne (projet/points-attendus/ et sa version claire,
                                # cartes dans projet/ et projet/liste/) ; DW_ENLIGNE = copie locale du site en ligne
python3 analyse.py          # première étude : 2024-25 et 2025-26 seulement, xG FotMob (../rendus/resultats.md)
```

Dépendances : Python 3, numpy, pandas, xgboost, Pillow (logos), curl.

Les données d'origine (tirs WhoScored, xG FotMob) ne sont pas publiées ici ; [analyse/export.sql](analyse/export.sql)
donne les requêtes qui les produisent depuis la base foot du projet
[foot_db](https://github.com/krosamont/foot_db). Les logos des clubs sont des marques de leurs propriétaires,
téléchargés à la construction de la page et non versionnés.

## Limites

- Poisson suppose les buts des deux équipes indépendants ; les nuls sont un peu sous-estimés (23,4 % contre 25,4 %).
- Les xG totaux d'un match résument mal une grosse occasion contre dix petites.
- Avant 2024-25, notre modèle ignore la position des défenseurs et du gardien : moins précis que FotMob tir par tir.
- Les xPts disent ce qu'auraient rapporté les occasions en moyenne, pas qui aurait dû gagner un match précis.

Data Workers · [data-workers.com](https://www.data-workers.com) · code sous licence MIT.
