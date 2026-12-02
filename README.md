# Points attendus : loi de Poisson ou xG arrondis ?

Deux façons de transformer les xG (expected goals) d'un match en points attendus, comparées au vrai classement sur
**10 734 matchs** des 5 grands championnats (Premier League, LaLiga, Serie A, Bundesliga, Ligue 1), de 2020-21 à 2025-26,
plus la saison 2026-27 en cours.

- **xG arrondis** : les xG des deux équipes arrondis au dixième ; la plus haute prend 3 points, l'autre 0, égalité = 1.
- **Loi de Poisson** : les xG d'une équipe sont la moyenne de ses buts ; P(k buts) = e^(−xG) × xG^k / k!. On croise
  les deux équipes (scores de 0-0 à 10-10, buts indépendants), puis points attendus (xPts) = 3 × P(victoire) + P(nul).

Page interactive : [data-workers.com/projets/points-attendus-xg](https://www.data-workers.com/projets/points-attendus-xg/).

## Résultats (2020-21 à 2025-26)

| | Poisson | xG arrondis |
|---|---|---|
| Écart moyen avec les points réels, sur une saison | **7,1 points** | 8,5 points |
| Ressemblance avec le vrai classement (corrélation des rangs) | **0,86** | 0,82 |
| Matchs nuls (réel : 25,4 %) | 23,6 % | 3,6 % |
| Points attendus / points réels | 1,006 | 1,079 |
| Prédire les points de la 2de moitié de saison avec la 1re (corrélation) | **0,73** | 0,68 |

Poisson est meilleur dans les 5 championnats. Les xG arrondis ne voient presque jamais de nul et gonflent les points de 8 %.
Les points attendus de Poisson sur la première moitié d'une saison prédisent mieux la seconde moitié que les points
réellement pris (0,73 contre 0,69). Détail : [rendus/resultats_toutes.md](rendus/resultats_toutes.md).

## Les xG avant 2024-25 : notre modèle

La base n'a les xG FotMob que depuis 2024-25. Pour 2020-21 à 2023-24, les xG viennent d'un modèle maison
([analyse/xg_modele.py](analyse/xg_modele.py)) : une régression logistique (numpy, méthode de Newton) entraînée sur les
43 665 tirs de 2024-25, avec des caractéristiques stables d'une saison à l'autre : distance, angle de tir, tête, corner,
coup franc direct, autre coup de pied arrêté, touche. Les penaltys valent leur taux de réussite (0,789). Les étiquettes
Opta « occasion franche » et « contre-attaque » sont écartées : leur saisie change avec les saisons (16 % puis 18 % des
tirs pour la première, 3 % puis 8 % pour la seconde).

Validation sur 60 843 tirs jamais vus (2025-26 et 2026-27) : AUC 0,778 (FotMob 0,814), calibration fidèle dans toutes
les tranches, corrélation avec FotMob de 0,85 tir par tir et 0,92 pour les xG d'une équipe sur un match ; sur les
saisons sans xG, le total d'xG suit le total de buts à 1 à 5 % près. Détail :
[rendus/validation_modele.md](rendus/validation_modele.md).

## Refaire l'étude

```bash
cd analyse
# 1. exports depuis la base foot (voir export.sql) -> data/tirs.csv, data/equipes_matchs.csv, data/logos_equipes.csv
python3 xg_modele.py        # modèle d'xG et validation -> data/equipes_matchs_xg.csv, ../rendus/validation*.{md,json}
python3 analyse_toutes.py   # les deux méthodes, toutes les saisons -> ../rendus/resultats_toutes.md, site_data.json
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
