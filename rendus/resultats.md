# Poisson contre xG arrondi : résultats

## 1. Match par match

3500 matchs (4 sans xG retirés), 7000 lignes équipe-match.

| | Points moyens | Part de nuls | Écart moyen avec le réel | Corrélation avec le réel |
|---|---|---|---|---|
| Réel | 1.374 | 25.2% | – | – |
| poisson | 1.384 | 23.0% (probabilité moyenne) | 0.932 | 0.532 |
| arrondi | 1.482 | 3.5% | 0.884 | 0.463 |

Score de Brier (3 issues, plus bas = mieux) : Poisson 0.537 · arrondi 0.854
Résultat « deviné » (issue la plus probable = issue réelle) : Poisson 58.2% · arrondi 57.3%

Calibration de Poisson (probabilité de victoire annoncée → victoires observées) :

| Victoire annoncée | Matchs | Annoncé | Observé |
|---|---|---|---|
| (0.0, 0.1] | 877.0 | 5% | 7% |
| (0.1, 0.2] | 1088.0 | 15% | 14% |
| (0.2, 0.3] | 1039.0 | 25% | 22% |
| (0.3, 0.4] | 916.0 | 35% | 35% |
| (0.4, 0.5] | 834.0 | 45% | 44% |
| (0.5, 0.6] | 722.0 | 55% | 52% |
| (0.6, 0.7] | 615.0 | 65% | 65% |
| (0.7, 0.8] | 478.0 | 75% | 72% |
| (0.8, 0.9] | 317.0 | 85% | 81% |
| (0.9, 1.0] | 114.0 | 93% | 96% |

Calibration des nuls :

| Nul annoncé | Matchs | Annoncé | Observé |
|---|---|---|---|
| (0.0, 0.15] | 1184.0 | 10% | 11% |
| (0.15, 0.2] | 1412.0 | 18% | 20% |
| (0.2, 0.25] | 1756.0 | 22% | 27% |
| (0.25, 0.3] | 1346.0 | 27% | 27% |
| (0.3, 0.4] | 984.0 | 34% | 34% |

## 2. Sur une saison (une ligne par équipe et par saison)

192 équipes-saisons.

| | Écart moyen avec les points réels | Corrélation | Corrélation des rangs (Spearman, moyenne des 10 championnats-saisons) |
|---|---|---|---|
| poisson | 6.5 pts | 0.911 | 0.883 |
| arrondi | 8.2 pts | 0.882 | 0.833 |

Par championnat (écart moyen en points sur une saison, Poisson / arrondi) :

| Championnat | Poisson | Arrondi | Points réels par match | Points arrondi par match |
|---|---|---|---|---|
| Premier League | 6.6 | 7.7 | 1.37 | 1.48 |
| LaLiga | 6.4 | 8.6 | 1.37 | 1.48 |
| Serie A | 7.2 | 8.7 | 1.36 | 1.48 |
| Bundesliga | 6.4 | 7.9 | 1.38 | 1.49 |
| Ligue 1 | 5.9 | 7.9 | 1.39 | 1.49 |

## 3. Prédire la seconde moitié de saison

Points par match de la seconde moitié, expliqués par la première moitié (corrélation, et écart moyen en points par match) :

| Indicateur de la 1re moitié | Corrélation avec les points de la 2de moitié | Écart moyen |
|---|---|---|
| Points réels | 0.694 | 0.309 |
| Poisson (xPts) | 0.729 | 0.262 |
| xG arrondi | 0.666 | 0.369 |

## 4. Plus gros écarts points réels - points attendus (Poisson)

| Saison | Championnat | Équipe | Réel | Poisson | Écart | Arrondi |
|---|---|---|---|---|---|---|
| 2025-2026 | LaLiga | Barcelona | 94 | 73.5 | +20.5 | 84 |
| 2025-2026 | Premier League | Aston Villa | 65 | 49.2 | +15.8 | 55 |
| 2025-2026 | Serie A | Napoli | 76 | 60.3 | +15.7 | 68 |
| 2024-2025 | Premier League | Nottingham Forest | 65 | 50.1 | +14.9 | 57 |
| 2024-2025 | Serie A | Napoli | 82 | 67.2 | +14.8 | 92 |
| 2025-2026 | Serie A | Pisa | 18 | 41.6 | -23.6 | 37 |
| 2025-2026 | Serie A | Verona | 21 | 42.4 | -21.4 | 41 |
| 2024-2025 | LaLiga | Real Valladolid | 16 | 35.6 | -19.6 | 34 |
| 2025-2026 | Premier League | Wolves | 20 | 39.3 | -19.3 | 34 |
| 2024-2025 | Serie A | Monza | 18 | 35.2 | -17.2 | 21 |

Écart type de (réel - attendu) sur une saison : Poisson 8.1 pts · arrondi 9.2 pts
Points attendus totaux / réels (tous championnats) : Poisson 1.008 · arrondi 1.079
