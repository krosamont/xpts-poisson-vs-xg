# Validation du modèle d'xG

Entraînement : 43665 tirs de 2024-25 (5 championnats). Penaltys : 0.789 (taux de réussite de 2024-25).

Coefficients :

| Variable | Coefficient |
|---|---|
| constante | -3.652 |
| distance | -0.142 |
| log_distance | +1.009 |
| angle | +2.386 |
| angle2 | -0.107 |
| tete | +0.197 |
| tete_distance | -0.158 |
| corner | -0.759 |
| coup_franc_direct | +0.703 |
| autre_cpa | -0.443 |
| touche | -0.531 |

## 1. Sur des tirs jamais vus (2025-26 et 2026-27), face à FotMob

60843 tirs, 6465 buts.

| | Log loss (plus bas = mieux) | Brier | AUC (plus haut = mieux) | xG totaux / buts |
|---|---|---|---|---|
| Notre modèle | 0.2820 | 0.0800 | 0.778 | 1.032 |
| FotMob | 0.2645 | 0.0753 | 0.814 | 1.056 |
| Référence : même probabilité pour tous les tirs | 0.3386 | 0.0950 | 0,500 | 1,000 |

Corrélation tir par tir entre notre modèle et FotMob : 0.847

## 2. Calibration (tirs jamais vus)

| xG du modèle | Tirs | xG moyen | Buts observés |
|---|---|---|---|
| (0.0, 0.03] | 10330.0 | 0.020 | 0.024 |
| (0.03, 0.06] | 15802.0 | 0.044 | 0.040 |
| (0.06, 0.1] | 14205.0 | 0.079 | 0.069 |
| (0.1, 0.15] | 8950.0 | 0.123 | 0.127 |
| (0.15, 0.25] | 6306.0 | 0.190 | 0.202 |
| (0.25, 0.4] | 2912.0 | 0.309 | 0.286 |
| (0.4, 0.6] | 1172.0 | 0.487 | 0.434 |
| (0.6, 1.0] | 1166.0 | 0.756 | 0.729 |

## 3. xG d'une équipe sur un match (jamais vus)

4695 équipes-matchs. Corrélation avec FotMob : 0.922 ; écart moyen : 0.247 xG ; corrélation avec les buts : modèle 0.501, FotMob 0.581.

## 4. Saison par saison : xG du modèle / buts réels (hors buts contre son camp)

| Saison | Tirs | Buts | xG du modèle | Rapport | xG FotMob / buts |
|---|---|---|---|---|---|
| 2020-2021 | 43233 | 4957 | 4710 | 0.950 | – |
| 2021-2022 | 45646 | 4971 | 4885 | 0.983 | – |
| 2022-2023 | 45735 | 4883 | 4846 | 0.992 | – |
| 2023-2024 | 45804 | 4906 | 4945 | 1.008 | – |
| 2024-2025 | 43665 | 4802 | 4802 | 1.000 | 1.021 |
| 2025-2026 | 44049 | 4711 | 4867 | 1.033 | 1.052 |
| 2026-2027 | 16794 | 1754 | 1802 | 1.027 | 1.066 |

## 4 bis. Par championnat, saisons sans xG (2020-21 à 2023-24) : xG du modèle / buts

| Championnat | Rapport |
|---|---|
| bundesliga | 0.934 |
| laliga | 1.009 |
| ligue-1 | 0.960 |
| premier-league | 1.010 |
| serie-a | 0.999 |
