# xG FotMob, quatre modèles et vrais résultats

## 2024-25 et 2025-26

### Tir par tir (87 714 tirs)

| Source | Log loss | Brier | AUC | xG / buts |
|---|---|---|---|---|
| fotmob | 0.2666 | 0.0760 | 0.815 | 1.036 |
| logistique | 0.2846 | 0.0809 | 0.779 | 1.016 |
| loso | 0.2752 | 0.0782 | 0.797 | 1.007 |
| moyenne | 0.2754 | 0.0783 | 0.797 | 1.010 |
| bagging | 0.2761 | 0.0785 | 0.795 | 1.010 |

### Match par match (3 504 matchs) : buts et résultat

| Source | Corrélation xG / buts (équipe-match) | Brier du résultat (V/N/D) | Log loss du résultat | Nuls prévus (réel : 25.2 %) |
|---|---|---|---|---|
| fotmob | 0.586 | 0.5369 | 0.9111 | 23.0 % |
| logistique | 0.504 | 0.5784 | 0.9750 | 23.3 % |
| loso | 0.527 | 0.5696 | 0.9607 | 23.5 % |
| moyenne | 0.526 | 0.5699 | 0.9613 | 23.4 % |
| bagging | 0.524 | 0.5710 | 0.9630 | 23.4 % |

### Sur une saison (192 équipes) : points attendus (Poisson) face aux vrais points

| Source | Écart moyen (pts) | Corrélation des rangs | Prédire la 2de moitié (corrélation ; vrais points : 0.694) |
|---|---|---|---|
| fotmob | 6.53 | 0.883 | 0.729 |
| logistique | 6.92 | 0.864 | 0.737 |
| loso | 6.79 | 0.861 | 0.735 |
| moyenne | 6.78 | 0.863 | 0.736 |
| bagging | 6.78 | 0.865 | 0.736 |

## 2025-26 seule (aucun modèle n'a vu ses buts)

### Tir par tir (44 049 tirs)

| Source | Log loss | Brier | AUC | xG / buts |
|---|---|---|---|---|
| fotmob | 0.2658 | 0.0757 | 0.813 | 1.052 |
| logistique | 0.2831 | 0.0802 | 0.777 | 1.033 |
| loso | 0.2743 | 0.0778 | 0.794 | 1.031 |
| moyenne | 0.2745 | 0.0778 | 0.794 | 1.032 |
| bagging | 0.2748 | 0.0779 | 0.793 | 1.031 |

### Match par match (1 752 matchs) : buts et résultat

| Source | Corrélation xG / buts (équipe-match) | Brier du résultat (V/N/D) | Log loss du résultat | Nuls prévus (réel : 25.5 %) |
|---|---|---|---|---|
| fotmob | 0.567 | 0.5480 | 0.9308 | 23.1 % |
| logistique | 0.483 | 0.5876 | 0.9910 | 23.3 % |
| loso | 0.509 | 0.5798 | 0.9784 | 23.4 % |
| moyenne | 0.507 | 0.5802 | 0.9792 | 23.4 % |
| bagging | 0.506 | 0.5810 | 0.9805 | 23.4 % |

### Sur une saison (96 équipes) : points attendus (Poisson) face aux vrais points

| Source | Écart moyen (pts) | Corrélation des rangs | Prédire la 2de moitié (corrélation ; vrais points : 0.699) |
|---|---|---|---|
| fotmob | 7.03 | 0.849 | 0.725 |
| logistique | 7.10 | 0.842 | 0.736 |
| loso | 6.89 | 0.841 | 0.737 |
| moyenne | 6.90 | 0.844 | 0.738 |
| bagging | 6.91 | 0.844 | 0.739 |

## 2026-27 en cours (aucun modèle n'a vu ses buts)

### Tir par tir (16 794 tirs)

| Source | Log loss | Brier | AUC | xG / buts |
|---|---|---|---|---|
| fotmob | 0.2612 | 0.0741 | 0.815 | 1.066 |
| logistique | 0.2793 | 0.0795 | 0.780 | 1.027 |
| loso | 0.2704 | 0.0771 | 0.799 | 1.036 |
| moyenne | 0.2704 | 0.0770 | 0.798 | 1.035 |
| bagging | 0.2709 | 0.0772 | 0.797 | 1.032 |

### Match par match (596 matchs) : buts et résultat

| Source | Corrélation xG / buts (équipe-match) | Brier du résultat (V/N/D) | Log loss du résultat | Nuls prévus (réel : 23.0 %) |
|---|---|---|---|---|
| fotmob | 0.610 | 0.5361 | 0.9088 | 21.4 % |
| logistique | 0.541 | 0.5775 | 0.9700 | 21.9 % |
| loso | 0.556 | 0.5716 | 0.9596 | 21.7 % |
| moyenne | 0.557 | 0.5716 | 0.9593 | 21.7 % |
| bagging | 0.556 | 0.5720 | 0.9599 | 21.8 % |

### Sur une saison (96 équipes) : points attendus (Poisson) face aux vrais points

| Source | Écart moyen (pts) | Corrélation des rangs | Prédire la 2de moitié (corrélation ; vrais points : 0.394) |
|---|---|---|---|
| fotmob | 3.59 | 0.761 | 0.527 |
| logistique | 3.75 | 0.706 | 0.529 |
| loso | 3.71 | 0.704 | 0.509 |
| moyenne | 3.71 | 0.702 | 0.509 |
| bagging | 3.71 | 0.709 | 0.510 |

