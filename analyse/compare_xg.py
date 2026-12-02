# Quatre façons d'estimer les xG des saisons qui n'en ont pas, comparées entre elles et aux xG de référence (2024-25, 2025-26).
#   1. logistique : la régression logistique de xg_modele.py, entraînée sur 2024-25 seulement
#   2. loso       : gradient boosting, une saison laissée de côté ; un modèle entraîné sur les 6 autres saisons
#   3. moyenne    : pour la saison s, moyenne de 6 modèles, chacun entraîné sur les autres saisons sauf s et une saison t
#                   (aucun modèle ne voit s : pas de fuite)
#   4. bagging    : pour la saison s, 10 modèles entraînés sur des tirages avec remise des MATCHS des 6 autres saisons, moyennés
# Gradient boosting : XGBoost. Contraintes de sens : la probabilité baisse avec la distance et monte avec l'angle. Penaltys : taux de réussite des
# saisons d'entraînement.
#   python3 compare_xg.py   (après xg_modele.py, qui écrit data/tirs_xg.csv)  -> ../rendus/comparaison_xg.md, data/tirs_xg4.csv
import json, sys, time
from math import exp, factorial
import numpy as np, pandas as pd

import xgboost as xgb
MOTEUR = f"XGBoost {xgb.__version__}"

T = pd.read_csv("data/tirs.csv")
T = T[T.x.notna() & T.y.notna()].reset_index(drop=True)
L1 = pd.read_csv("data/tirs_xg.csv")                       # la régression logistique (même ordre de lignes après le même filtre)
assert len(L1) == len(T) and (L1.ws_match_id.values == T.ws_match_id.values).all()
T["logistique"] = L1.xg_modele.values
SAISONS = sorted(T.season.unique())
SIT = ["FromCorner", "FreeKick", "SetPiece", "ThrowInSetPiece"]


def caracs(t):
    dx = (105 - t.x).clip(lower=.5); dy = (t.y - 34).abs(); d = np.hypot(dx, dy)
    ang = np.arctan2(7.32 * dx, dx ** 2 + dy ** 2 - 3.66 ** 2); ang = np.where(ang < 0, ang + np.pi, ang)
    s = t.situation.fillna("RegularPlay")
    X = pd.DataFrame({"distance": d, "angle": ang, "dx": dx, "dy": dy, "tete": t.is_header})
    for k in SIT: X[k] = (s == k).astype(float)
    return X


MONO = (-1, 1, 0, 0, 0) + (0,) * len(SIT)                    # distance ↓, angle ↑
X_all = caracs(T); y_all = T.but.values; pen = T.is_penalty.values == 1
idx_s = {s: np.where(T.season.values == s)[0] for s in SAISONS}


def ajuste(idx, val=None, graine=0, poids=None):
    """XGBoost sur les tirs idx (hors penaltys). Arrêt anticipé sur val (une saison mise de côté) ou, à défaut,
    sur 10 % des matchs d'entraînement. poids : un poids par tir de T (bagging). Renvoie le modèle et le taux des penaltys."""
    i = idx[~pen[idx]]
    if val is None:
        mt = np.unique(T.ws_match_id.values[i]); rng = np.random.default_rng(graine)
        v = np.isin(T.ws_match_id.values[i], rng.choice(mt, len(mt) // 10, replace=False)); val, i = i[v], i[~v]
    else:
        val = val[~pen[val]]
    P = {"objective": "binary:logistic", "eval_metric": "logloss", "eta": .05, "max_depth": 5, "min_child_weight": 50,
         "subsample": .9, "colsample_bytree": .9, "lambda": 1.0, "monotone_constraints": str(MONO), "tree_method": "hist",
         "seed": graine, "nthread": 8}
    dtr = xgb.DMatrix(X_all.iloc[i], label=y_all[i], weight=None if poids is None else poids[i])
    dva = xgb.DMatrix(X_all.iloc[val], label=y_all[val])
    m = xgb.train(P, dtr, num_boost_round=1000, evals=[(dva, "val")], early_stopping_rounds=40, verbose_eval=False)
    pi = idx[pen[idx]]
    taux = np.average(y_all[pi], weights=None if poids is None else poids[pi])
    return m, taux


def predit(m, taux, idx):
    return np.where(pen[idx], taux, m.predict(xgb.DMatrix(X_all.iloc[idx]), iteration_range=(0, m.best_iteration + 1)))


for c in ("loso", "moyenne", "bagging"): T[c] = np.nan
t0 = time.time(); arbres = {}
if "--resume" in sys.argv:              # relit les xG déjà calculés (data/tirs_xg4.csv) sans réentraîner
    _r = pd.read_csv("data/tirs_xg4.csv"); assert len(_r) == len(T)
    for c in ("loso", "moyenne", "bagging"): T[c] = _r[c].values
for s in ([] if "--resume" in sys.argv else SAISONS):
    autres = [u for u in SAISONS if u != s]
    tr = np.concatenate([idx_s[u] for u in autres])
    # 2. un modèle sur les 6 autres saisons
    m, tx = ajuste(tr); T.loc[idx_s[s], "loso"] = predit(m, tx, idx_s[s]); arbres[s] = m.best_iteration
    # 3. moyenne de 6 modèles : chacun sans s ni t, arrêt anticipé sur t
    acc = np.zeros(len(idx_s[s]))
    for k, t in enumerate(autres):
        m, tx = ajuste(np.concatenate([idx_s[u] for u in autres if u != t]), val=idx_s[t], graine=k); acc += predit(m, tx, idx_s[s])
    T.loc[idx_s[s], "moyenne"] = acc / len(autres)
    # 4. bagging : 10 tirages avec remise des matchs des 6 autres saisons (poids = nombre de fois où le match est tiré)
    mt = T.ws_match_id.values[tr]; uniq = np.unique(mt); acc = np.zeros(len(idx_s[s]))
    for b in range(10):
        rng = np.random.default_rng(100 + b); cnt = pd.Series(rng.choice(uniq, len(uniq), replace=True)).value_counts()
        wt = np.zeros(len(T)); wt[tr] = pd.Series(mt).map(cnt).fillna(0).values
        garde = tr[wt[tr] > 0]
        m, tx = ajuste(garde, graine=b, poids=wt); acc += predit(m, tx, idx_s[s])
    T.loc[idx_s[s], "bagging"] = acc / 10
    print(f"{s} fait ({time.time() - t0:.0f} s, {arbres[s]} arbres)", flush=True)

M = ["logistique", "loso", "moyenne", "bagging"]
L = []


def w(x=""): L.append(x)


def logloss(y, p): p = np.clip(p, 1e-6, 1 - 1e-6); return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def auc(y, p):
    r = pd.Series(p).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


w(f"# Quatre méthodes d'estimation des xG ({MOTEUR})"); w()
w("Chaque saison est prédite par des modèles qui n'ont pas vu ses buts (sauf la logistique sur 2024-25, sa saison d'entraînement)."); w()
w("## 1. Tir par tir, toutes saisons"); w()
w("| Méthode | Log loss | Brier | AUC | xG / buts |"); w("|---|---|---|---|---|")
y = T.but.values
for m in M: w(f"| {m} | {logloss(y, T[m].values):.4f} | {np.mean((T[m] - y) ** 2):.4f} | {auc(y, T[m].values):.3f} | {T[m].sum() / y.sum():.3f} |")
w(); w("## 2. Saison par saison : log loss (xG / buts)"); w()
w("| Saison | " + " | ".join(M) + " |"); w("|---|" + "---|" * len(M))
for s, g in T.groupby("season"):
    w(f"| {s} | " + " | ".join(f"{logloss(g.but.values, g[m].values):.4f} ({g[m].sum() / g.but.sum():.3f})" for m in M) + " |")
w(); w("## 3. Par championnat, saisons 2020-21 à 2023-24 : xG / buts"); w()
w("| Championnat | " + " | ".join(M) + " |"); w("|---|" + "---|" * len(M))
for c, g in T[T.season < "2024-2025"].groupby("competition"): w(f"| {c} | " + " | ".join(f"{g[m].sum() / g.but.sum():.3f}" for m in M) + " |")
R = T[T.xg.notna() & T.season.isin(["2024-2025", "2025-2026"])]
w(); w("## 4. Face aux xG de référence (2024-25, 2025-26)"); w()
w("| Méthode | Corrélation tir par tir | Log loss | AUC |"); w("|---|---|---|---|")
for m in M + ["xg"]: w(f"| {m if m != 'xg' else 'référence'} | {np.corrcoef(R[m], R.xg)[0, 1]:.3f} | {logloss(R.but.values, R[m].values):.4f} | {auc(R.but.values, R[m].values):.3f} |")
# calibration
w(); w("## 5. Calibration (toutes saisons) : buts observés par tranche d'xG"); w()
bins = [0, .03, .06, .1, .15, .25, .4, .6, 1]
w("| Tranche | " + " | ".join(M) + " |"); w("|---|" + "---|" * len(M))
cal = {m: T.groupby(pd.cut(T[m], bins), observed=False).agg(p=(m, "mean"), o=("but", "mean")) for m in M}
for k in cal[M[0]].index: w(f"| {k} | " + " | ".join(f"{cal[m].loc[k, 'p']:.3f} → {cal[m].loc[k, 'o']:.3f}" for m in M) + " |")

# points attendus : par équipe et par match, puis Poisson ; comparaison aux xG de référence et au vrai classement
E = pd.read_csv("data/equipes_matchs.csv")
agg = T.groupby(["ws_match_id", "ws_team_id"])[M].sum().reset_index()
E = E.merge(agg, on=["ws_match_id", "ws_team_id"], how="left").fillna({m: 0 for m in M})
o = E[["ws_match_id", "ws_team_id"] + M].rename(columns={"ws_team_id": "adv", **{m: m + "_c" for m in M}})
E = E.merge(E[["ws_match_id", "ws_team_id"]].rename(columns={"ws_team_id": "adv"}), on="ws_match_id")
E = E[E.adv != E.ws_team_id].merge(o, on=["ws_match_id", "adv"])
_c = {}


def pois(l): return np.array([exp(-l) * l ** k / factorial(k) for k in range(11)])


def xpts(a, b):
    k = (round(a, 3), round(b, 3))
    if k not in _c:
        Mx = np.outer(pois(a), pois(b)); _c[k] = 3 * np.tril(Mx, -1).sum() + np.trace(Mx)
    return _c[k]


FIN = [s for s in SAISONS if s != "2026-2027"]
E = E[E.season.isin(FIN)].copy()
for m in M: E["xp_" + m] = [xpts(a, b) for a, b in zip(E[m], E[m + "_c"])]
ref = E.xg.notna() & E.xg_against.notna() & E.season.isin(["2024-2025", "2025-2026"])   # quelques vieux matchs en ont : saisons partielles
E.loc[ref, "xp_ref"] = [xpts(a, b) for a, b in zip(E.xg[ref], E.xg_against[ref])]
S = E.groupby(["competition", "season", "team"])[["points"] + ["xp_" + m for m in M] + ["xp_ref"]].sum(min_count=1)
w(); w("## 6. Points attendus (Poisson) : proximité avec ceux des xG de référence (2024-25, 2025-26)"); w()
w("| Méthode | Corrélation sur une saison | Écart moyen (pts) | Écart moyen de rang |"); w("|---|---|---|---|")
Sr = S[S.xp_ref.notna()]
for m in M:
    rk = Sr.groupby(level=[0, 1]).apply(lambda g: (g["xp_" + m].rank(ascending=False) - g.xp_ref.rank(ascending=False)).abs().mean()).mean()
    w(f"| {m} | {np.corrcoef(Sr['xp_' + m], Sr.xp_ref)[0, 1]:.3f} | {(Sr['xp_' + m] - Sr.xp_ref).abs().mean():.2f} | {rk:.2f} |")
w(); w("## 7. Points attendus face au vrai classement, saisons 2020-21 à 2025-26"); w()
w("| Méthode | Écart moyen sur une saison | Corrélation des rangs |"); w("|---|---|---|")
for m in M + ["ref"]:
    c = "xp_" + m; Sx = S[S[c].notna()]
    sp = Sx.groupby(level=[0, 1]).apply(lambda g: g[c].rank().corr(g.points.rank())).mean()
    w(f"| {m if m != 'ref' else 'référence (2024-26 seulement)'} | {(Sx[c] - Sx.points).abs().mean():.2f} | {sp:.3f} |")
open("../rendus/comparaison_xg.md", "w").write("\n".join(L) + "\n")
T[["competition", "season", "ws_match_id", "ws_team_id", "but", "xg"] + M].to_csv("data/tirs_xg4.csv", index=False)
print("\n".join(L))
