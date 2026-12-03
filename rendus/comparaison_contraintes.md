# Contraintes de sens dans XGBoost « moyenne sans fuite »

- **libre** : distance, angle, dx, dy, tête, phase de jeu ; aucune contrainte
- **actuel** : idem, contraintes distance (−) et angle (+) ; dx et dy libres
- **complet** : sans dx ni dy ; contraintes distance (−) et angle (+), donc vraiment garanties
- **tout** : dx et dy gardés et contraints aussi (−) : reculer un tir dans l'axe du but ne peut plus faire monter son xG

## 1. Cas absurdes : tir reculé de 1 m dans l'axe du but, l'xG monte

Tirs hors penaltys de 2021-22 (prédits par les 6 modèles qui ne l'ont pas vue). Seuil : + 0,005 xG.

| Version | Tirs où l'xG monte | Monte de plus de 0,005 | Hausse maximale |
|---|---|---|---|
| libre | 28.6 % | 17.80 % | +0.483 |
| actuel | 28.1 % | 16.97 % | +0.487 |
| complet | 0.0 % | 0.00 % | +0.000 |
| tout | 0.0 % | 0.00 % | +0.000 |

## 2. Tir par tir, toutes saisons (chaque saison prédite sans ses buts)

| Version | Log loss | AUC | xG / buts |
|---|---|---|---|
| libre | 0.2752 | 0.7991 | 1.002 |
| actuel | 0.2749 | 0.7999 | 1.002 |
| complet | 0.2810 | 0.7877 | 1.001 |
| tout | 0.2806 | 0.7884 | 1.001 |

| Saison | libre | actuel | complet | tout |
|---|---|---|---|---|
| 2020-2021 | 0.2807 (0.955) | 0.2805 (0.955) | 0.2852 (0.948) | 0.2848 (0.948) |
| 2021-2022 | 0.2753 (0.996) | 0.2752 (0.997) | 0.2784 (0.984) | 0.2780 (0.984) |
| 2022-2023 | 0.2741 (1.013) | 0.2741 (1.014) | 0.2795 (0.998) | 0.2791 (0.999) |
| 2023-2024 | 0.2710 (1.017) | 0.2707 (1.018) | 0.2771 (1.015) | 0.2768 (1.015) |
| 2024-2025 | 0.2770 (0.989) | 0.2763 (0.988) | 0.2849 (1.006) | 0.2847 (1.006) |
| 2025-2026 | 0.2747 (1.032) | 0.2745 (1.032) | 0.2821 (1.045) | 0.2817 (1.045) |
| 2026-2027 | 0.2711 (1.036) | 0.2704 (1.035) | 0.2784 (1.033) | 0.2780 (1.033) |

## 3. Calibration : buts observés par tranche d'xG

| Tranche | libre | actuel | complet | tout |
|---|---|---|---|---|
| (0.0, 0.03] | 0.021 → 0.022 | 0.020 → 0.021 | 0.022 → 0.023 | 0.021 → 0.023 |
| (0.03, 0.06] | 0.043 → 0.043 | 0.043 → 0.043 | 0.043 → 0.043 | 0.043 → 0.043 |
| (0.06, 0.1] | 0.077 → 0.074 | 0.078 → 0.074 | 0.078 → 0.077 | 0.078 → 0.075 |
| (0.1, 0.15] | 0.124 → 0.122 | 0.123 → 0.122 | 0.123 → 0.128 | 0.124 → 0.127 |
| (0.15, 0.25] | 0.190 → 0.191 | 0.190 → 0.192 | 0.191 → 0.189 | 0.190 → 0.191 |
| (0.25, 0.4] | 0.309 → 0.307 | 0.309 → 0.307 | 0.305 → 0.303 | 0.308 → 0.302 |
| (0.4, 0.6] | 0.479 → 0.499 | 0.479 → 0.497 | 0.468 → 0.459 | 0.469 → 0.459 |
| (0.6, 1.0] | 0.764 → 0.764 | 0.765 → 0.763 | 0.777 → 0.775 | 0.771 → 0.770 |

## 4. Points attendus (Poisson)

### 2020-21 à 2025-26, face au vrai classement (582 équipes-saisons)

| Version | Écart aux vrais points | Corrélation des rangs | Prédire la 2de moitié | Écart aux points FotMob | Écart de rang avec FotMob |
|---|---|---|---|---|---|
| libre | 7.16 | 0.853 | 0.733 | – | – |
| actuel | 7.17 | 0.851 | 0.732 | – | – |
| complet | 7.20 | 0.848 | 0.735 | – | – |
| tout | 7.19 | 0.848 | 0.735 | – | – |

### 2024-25 et 2025-26 : face à FotMob et au vrai classement (192 équipes-saisons)

| Version | Écart aux vrais points | Corrélation des rangs | Prédire la 2de moitié | Écart aux points FotMob | Écart de rang avec FotMob |
|---|---|---|---|---|---|
| libre | 6.78 | 0.865 | 0.736 | 1.60 | 0.85 |
| actuel | 6.78 | 0.863 | 0.736 | 1.61 | 0.87 |
| complet | 6.84 | 0.862 | 0.737 | 1.56 | 0.93 |
| tout | 6.84 | 0.859 | 0.736 | 1.55 | 0.92 |
| fotmob | 6.53 | 0.883 | 0.729 | 0.00 | 0.00 |

