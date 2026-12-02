# Quatre méthodes d'estimation des xG (XGBoost 3.4.1)

Chaque saison est prédite par des modèles qui n'ont pas vu ses buts (sauf la logistique sur 2024-25, sa saison d'entraînement).

## 1. Tir par tir, toutes saisons

| Méthode | Log loss | Brier | AUC | xG / buts |
|---|---|---|---|---|
| logistique | 0.2823 | 0.0803 | 0.786 | 0.996 |
| loso | 0.2748 | 0.0783 | 0.800 | 1.001 |
| moyenne | 0.2749 | 0.0784 | 0.800 | 1.002 |
| bagging | 0.2753 | 0.0785 | 0.799 | 1.002 |

## 2. Saison par saison : log loss (xG / buts)

| Saison | logistique | loso | moyenne | bagging |
|---|---|---|---|---|
| 2020-2021 | 0.2870 (0.950) | 0.2807 (0.953) | 0.2805 (0.955) | 0.2807 (0.955) |
| 2021-2022 | 0.2800 (0.983) | 0.2755 (0.996) | 0.2752 (0.997) | 0.2753 (0.997) |
| 2022-2023 | 0.2810 (0.992) | 0.2738 (1.014) | 0.2741 (1.014) | 0.2742 (1.014) |
| 2023-2024 | 0.2783 (1.008) | 0.2704 (1.016) | 0.2707 (1.018) | 0.2711 (1.015) |
| 2024-2025 | 0.2861 (1.000) | 0.2761 (0.985) | 0.2763 (0.988) | 0.2774 (0.991) |
| 2025-2026 | 0.2831 (1.033) | 0.2743 (1.031) | 0.2745 (1.032) | 0.2748 (1.031) |
| 2026-2027 | 0.2793 (1.027) | 0.2704 (1.036) | 0.2704 (1.035) | 0.2709 (1.032) |

## 3. Par championnat, saisons 2020-21 à 2023-24 : xG / buts

| Championnat | logistique | loso | moyenne | bagging |
|---|---|---|---|---|
| bundesliga | 0.934 | 0.945 | 0.947 | 0.946 |
| laliga | 1.009 | 1.018 | 1.021 | 1.020 |
| ligue-1 | 0.960 | 0.979 | 0.979 | 0.978 |
| premier-league | 1.010 | 1.022 | 1.024 | 1.023 |
| serie-a | 0.999 | 1.004 | 1.005 | 1.005 |

## 4. Face aux xG de référence (2024-25, 2025-26)

| Méthode | Corrélation tir par tir | Log loss | AUC |
|---|---|---|---|
| logistique | 0.847 | 0.2846 | 0.779 |
| loso | 0.826 | 0.2752 | 0.797 |
| moyenne | 0.830 | 0.2754 | 0.797 |
| bagging | 0.835 | 0.2761 | 0.795 |
| référence | 1.000 | 0.2666 | 0.815 |

## 5. Calibration (toutes saisons) : buts observés par tranche d'xG

| Tranche | logistique | loso | moyenne | bagging |
|---|---|---|---|---|
| (0.0, 0.03] | 0.020 → 0.022 | 0.020 → 0.022 | 0.020 → 0.021 | 0.020 → 0.021 |
| (0.03, 0.06] | 0.044 → 0.040 | 0.043 → 0.043 | 0.043 → 0.043 | 0.043 → 0.043 |
| (0.06, 0.1] | 0.079 → 0.073 | 0.078 → 0.075 | 0.078 → 0.074 | 0.077 → 0.074 |
| (0.1, 0.15] | 0.123 → 0.134 | 0.124 → 0.121 | 0.123 → 0.122 | 0.124 → 0.121 |
| (0.15, 0.25] | 0.189 → 0.202 | 0.191 → 0.194 | 0.190 → 0.192 | 0.190 → 0.193 |
| (0.25, 0.4] | 0.309 → 0.312 | 0.309 → 0.304 | 0.309 → 0.307 | 0.308 → 0.310 |
| (0.4, 0.6] | 0.486 → 0.448 | 0.479 → 0.496 | 0.479 → 0.497 | 0.478 → 0.494 |
| (0.6, 1.0] | 0.757 → 0.759 | 0.765 → 0.763 | 0.765 → 0.763 | 0.765 → 0.764 |

## 6. Points attendus (Poisson) : proximité avec ceux des xG de référence (2024-25, 2025-26)

| Méthode | Corrélation sur une saison | Écart moyen (pts) | Écart moyen de rang |
|---|---|---|---|
| logistique | 0.984 | 1.64 | 0.92 |
| loso | 0.984 | 1.63 | 0.90 |
| moyenne | 0.984 | 1.64 | 0.88 |
| bagging | 0.984 | 1.62 | 0.85 |

## 7. Points attendus face au vrai classement, saisons 2020-21 à 2025-26

| Méthode | Écart moyen sur une saison | Corrélation des rangs |
|---|---|---|
| logistique | 7.26 | 0.849 |
| loso | 7.17 | 0.851 |
| moyenne | 7.17 | 0.851 |
| bagging | 7.17 | 0.853 |
| référence (2024-26 seulement) | 6.53 | 0.883 |
