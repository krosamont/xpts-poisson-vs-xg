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
| Points par match | 1.381 | 1.387 | 1.335 |
| Matchs nuls | 23.7% | 22.4% | 33.0% |
| Écart moyen avec les points réels, sur une saison | – | 5.8 | 6.4 |
| Corrélation avec le vrai classement | – | 0.924 | 0.901 |
| Points attendus / réels | – | 1.004 | 0.966 |
| Prédire la 2de moitié de saison (corrélation ; points réels : 0.673) | – | 0.698 | 0.677 |

Par saison (écart moyen sur une saison, Poisson / xG arrondis ; corrélation avec le vrai classement) :

- 2023-2024 : 5.5 / 6.2 ; 0.911 / 0.868
- 2024-2025 : 5.8 / 7.6 ; 0.896 / 0.928
- 2025-2026 : 6.1 / 5.2 ; 0.965 / 0.906

Sur les 5 championnats (2020-21 à 2025-26), l'écart de points sur une saison est presque une égalité (7,1 avec Poisson, 7,0 avec les xG arrondis), mais Poisson classe mieux les équipes dans chaque saison et chaque championnat, voit les nuls (23,6 % contre 35,1 % ; 25,4 % en vrai) et prédit mieux la seconde moitié de saison (0,73 contre 0,70 ; vrais points : 0,69).

## Les xG avant 2024-25 : notre modèle

La base n'a les xG FotMob que depuis 2024-25. Pour 2020-21 à 2023-24, les xG viennent d'un modèle maison
([analyse/xg_modele.py](analyse/xg_modele.py)) : une régression logistique (numpy, méthode de Newton) entraînée sur les
43 665 tirs de 2024-25, avec des caractéristiques stables d'une saison à l'autre : distance, angle de tir, tête, corner,
coup franc direct, autre coup de pied arrêté, touche. Les penaltys valent leur taux de réussite (0,789). Les étiquettes
Opta « occasion franche » et « contre-attaque » sont écartées : leur saisie change avec les saisons (16 % puis 18 % des
tirs pour la première, 3 % puis 8 % pour la seconde).

Validation sur 60 843 tirs jamais vus (2025-26 et 2026-27) : AUC 0,778 (FotMob 0,814), calibration fidèle dans toutes
les tranches, corrélation avec FotMob de 0,85 tir par tir et 0,92 pour les xG d'une équipe sur un match ; sur les
saisons sans xG, le total d'xG suit le total de buts à 1 à 5 % près. Coefficients : [rendus/modele_xg.json](rendus/modele_xg.json).

## Refaire l'étude

```bash
cd analyse
# 1. exports depuis la base foot (voir export.sql) -> data/tirs.csv, data/equipes_matchs.csv, data/logos_equipes.csv
python3 xg_modele.py        # modèle d'xG et validation -> data/equipes_matchs_xg.csv, ../rendus/validation*.{md,json}
python3 analyse_toutes.py   # les deux méthodes, toutes les saisons -> ../rendus/ (page) et ../rendus/ligue1_3_saisons/ (ce dépôt)
python3 build_page.py       # page autonome + logos (DW_SITE = dossier du site data-workers.com)
python3 build_page_enligne.py   # la page au format du site en ligne (projet/points-attendus/ et sa version claire,
                                # cartes dans projet/ et projet/liste/) ; DW_ENLIGNE = copie locale du site en ligne
python3 analyse.py          # première étude : 2024-25 et 2025-26 seulement, xG FotMob (../rendus/resultats.md)
```

Dépendances : Python 3, numpy, pandas, Pillow (logos), curl.

Les données d'origine (tirs WhoScored, xG FotMob) ne sont pas publiées ici ; [analyse/export.sql](analyse/export.sql)
donne les requêtes qui les produisent depuis la base foot du projet
[foot_db](https://github.com/krosamont/foot_db). Les logos des clubs sont des marques de leurs propriétaires,
téléchargés à la construction de la page et non versionnés.

## Limites

- Poisson suppose les buts des deux équipes indépendants ; les nuls sont un peu sous-estimés (23,6 % contre 25,4 %).
- Les xG totaux d'un match résument mal une grosse occasion contre dix petites.
- Avant 2024-25, notre modèle ignore la position des défenseurs et du gardien : un peu moins précis que FotMob.
- Les xPts disent ce qu'auraient rapporté les occasions en moyenne, pas qui aurait dû gagner un match précis.

Data Workers · [data-workers.com](https://www.data-workers.com) · code sous licence MIT.
