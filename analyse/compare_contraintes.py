# Les contraintes de sens dans XGBoost « moyenne sans fuite » : faut-il les imposer ?
#   libre   : mêmes caractéristiques qu'aujourd'hui, aucune contrainte
#   actuel  : contraintes sur la distance (−) et l'angle (+), dx et dy libres (déjà calculé : data/tirs_xg4.csv, colonne moyenne)
#   complet : sans dx ni dy, contraintes sur la distance et l'angle : la règle est alors vraiment garantie
# Cas absurdes : on recule chaque tir de 1 m dans l'axe du but (même direction) ; l'xG ne devrait pas monter.
#   ../.venv/bin/python compare_contraintes.py  -> ../rendus/comparaison_contraintes.md, data/tirs_xg_contraintes.csv
import time
from math import exp, factorial
import numpy as np, pandas as pd, xgboost as xgb

T = pd.read_csv("data/tirs.csv"); T = T[T.x.notna() & T.y.notna()].reset_index(drop=True)
R4 = pd.read_csv("data/tirs_xg4.csv"); assert len(R4) == len(T)
T["actuel"] = R4.moyenne.values; T["fotmob"] = R4.xg.values
SAISONS = sorted(T.season.unique()); SIT = ["FromCorner", "FreeKick", "SetPiece", "ThrowInSetPiece"]
y_all = T.but.values; pen = T.is_penalty.values == 1
idx_s = {s: np.where(T.season.values == s)[0] for s in SAISONS}


def caracs(x, y, tete, sit, avec_dxdy=True):
    dx = np.clip(105 - x, .5, None); dy = np.abs(y - 34); d = np.hypot(dx, dy)
    ang = np.arctan2(7.32 * dx, dx ** 2 + dy ** 2 - 3.66 ** 2); ang = np.where(ang < 0, ang + np.pi, ang)
    X = {"distance": d, "angle": ang}
    if avec_dxdy: X.update(dx=dx, dy=dy)
    X["tete"] = tete
    for k in SIT: X[k] = (sit == k).astype(float)
    return pd.DataFrame(X)


SITU = T.situation.fillna("RegularPlay").values
VAR = {"libre": dict(dxdy=True, mono=None), "complet": dict(dxdy=False, mono=(-1, 1, 0) + (0,) * len(SIT)),
       "tout": dict(dxdy=True, mono=(-1, 1, -1, -1, 0) + (0,) * len(SIT))}   # dx et dy contraints aussi (plus loin de la ligne ou du centre = moins dangereux)
# tirs reculés de 1 m dans l'axe du but (pour les cas absurdes), hors penaltys
dx0 = np.clip(105 - T.x.values, .5, None); dy0 = T.y.values - 34; d0 = np.hypot(dx0, dy0)
k = (d0 + 1) / d0; X_rec = {}
for v, o in {**VAR, "actuel": dict(dxdy=True)}.items():
    X_rec[v] = (caracs(T.x.values, T.y.values, T.is_header.values, SITU, o["dxdy"]),
                caracs(105 - dx0 * k, 34 + dy0 * k, T.is_header.values, SITU, o["dxdy"]))


def ajuste(X, idx, val, mono, graine):
    i = idx[~pen[idx]]; val = val[~pen[val]]
    P = {"objective": "binary:logistic", "eval_metric": "logloss", "eta": .05, "max_depth": 5, "min_child_weight": 50,
         "subsample": .9, "colsample_bytree": .9, "lambda": 1.0, "tree_method": "hist", "seed": graine, "nthread": 8}
    if mono: P["monotone_constraints"] = str(mono)
    m = xgb.train(P, xgb.DMatrix(X.iloc[i], label=y_all[i]), num_boost_round=1000,
                  evals=[(xgb.DMatrix(X.iloc[val], label=y_all[val]), "val")], early_stopping_rounds=40, verbose_eval=False)
    return m, y_all[idx[pen[idx]]].mean()


def pr(m, X): return m.predict(xgb.DMatrix(X), iteration_range=(0, m.best_iteration + 1))


absurde = {}
t0 = time.time()
for v, o in VAR.items():
    X, Xr = X_rec[v]; T[v] = np.nan; a_av = np.zeros(len(T)); a_ap = np.zeros(len(T)); vus = np.zeros(len(T), bool)
    for s in SAISONS:
        autres = [u for u in SAISONS if u != s]; acc = np.zeros(len(idx_s[s])); av = np.zeros(len(idx_s[s])); ap = np.zeros(len(idx_s[s]))
        for g, t in enumerate(autres):
            m, tx = ajuste(X, np.concatenate([idx_s[u] for u in autres if u != t]), idx_s[t], o["mono"], g)
            acc += np.where(pen[idx_s[s]], tx, pr(m, X.iloc[idx_s[s]]))
            av += pr(m, X.iloc[idx_s[s]]); ap += pr(m, Xr.iloc[idx_s[s]])
        T.loc[idx_s[s], v] = acc / len(autres); a_av[idx_s[s]] = av / len(autres); a_ap[idx_s[s]] = ap / len(autres)
        print(f"{v} {s} fait ({time.time() - t0:.0f} s)", flush=True)
    absurde[v] = (a_av, a_ap)
# cas absurdes de la version actuelle : on ne garde pas ses modèles ; on la réentraîne sur une saison pour le mesurer
X, Xr = X_rec["actuel"]; s = "2021-2022"; autres = [u for u in SAISONS if u != s]; av = np.zeros(len(idx_s[s])); ap = np.zeros(len(idx_s[s]))
for g, t in enumerate(autres):
    m, _ = ajuste(X, np.concatenate([idx_s[u] for u in autres if u != t]), idx_s[t], (-1, 1, 0, 0, 0) + (0,) * len(SIT), g)
    av += pr(m, X.iloc[idx_s[s]]); ap += pr(m, Xr.iloc[idx_s[s]])
av /= len(autres); ap /= len(autres)
print(f"actuel (cas absurdes, {s}) fait ({time.time() - t0:.0f} s)", flush=True)

M = ["libre", "actuel", "complet", "tout"]
L = []
def w(x=""): L.append(x)
def ll(y, p): p = np.clip(p, 1e-6, 1 - 1e-6); return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
def auc(y, p):
    r = pd.Series(p).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


w("# Contraintes de sens dans XGBoost « moyenne sans fuite »"); w()
w("- **libre** : distance, angle, dx, dy, tête, phase de jeu ; aucune contrainte")
w("- **actuel** : idem, contraintes distance (−) et angle (+) ; dx et dy libres")
w("- **complet** : sans dx ni dy ; contraintes distance (−) et angle (+), donc vraiment garanties")
w("- **tout** : dx et dy gardés et contraints aussi (−) : reculer un tir dans l'axe du but ne peut plus faire monter son xG"); w()
w("## 1. Cas absurdes : tir reculé de 1 m dans l'axe du but, l'xG monte"); w()
w("Tirs hors penaltys de 2021-22 (prédits par les 6 modèles qui ne l'ont pas vue). Seuil : + 0,005 xG.")
w(); w("| Version | Tirs où l'xG monte | Monte de plus de 0,005 | Hausse maximale |"); w("|---|---|---|---|")
i21 = idx_s["2021-2022"]; ok = ~pen[i21]
for v in M:
    a, b = (av, ap) if v == "actuel" else (absurde[v][0][i21], absurde[v][1][i21])
    dlt = (b - a)[ok]
    w(f"| {v} | {100 * (dlt > 1e-9).mean():.1f} % | {100 * (dlt > .005).mean():.2f} % | {dlt.max():+.3f} |")
w(); w("## 2. Tir par tir, toutes saisons (chaque saison prédite sans ses buts)"); w()
w("| Version | Log loss | AUC | xG / buts |"); w("|---|---|---|---|")
for v in M: w(f"| {v} | {ll(y_all, T[v].values):.4f} | {auc(y_all, T[v].values):.4f} | {T[v].sum() / y_all.sum():.3f} |")
w(); w("| Saison | " + " | ".join(M) + " |"); w("|---|" + "---|" * len(M))
for s, g in T.groupby("season"): w(f"| {s} | " + " | ".join(f"{ll(g.but.values, g[v].values):.4f} ({g[v].sum() / g.but.sum():.3f})" for v in M) + " |")
w(); w("## 3. Calibration : buts observés par tranche d'xG"); w()
bins = [0, .03, .06, .1, .15, .25, .4, .6, 1]
w("| Tranche | " + " | ".join(M) + " |"); w("|---|" + "---|" * len(M))
cal = {v: T.groupby(pd.cut(T[v], bins), observed=False).agg(p=(v, "mean"), o=("but", "mean")) for v in M}
for k in cal[M[0]].index: w(f"| {k} | " + " | ".join(f"{cal[v].loc[k, 'p']:.3f} → {cal[v].loc[k, 'o']:.3f}" for v in M) + " |")

# points attendus
def pois(l): return np.array([exp(-l) * l ** k / factorial(k) for k in range(11)])
_c = {}
def probas(a, b):
    key = (round(a, 3), round(b, 3))
    if key not in _c: X_ = np.outer(pois(a), pois(b)); _c[key] = (np.tril(X_, -1).sum(), np.trace(X_))
    return _c[key]
E = pd.read_csv("data/equipes_matchs.csv"); C = M + ["fotmob"]
a = T.groupby(["ws_match_id", "ws_team_id"])[C].sum().reset_index()
E = E.merge(a, on=["ws_match_id", "ws_team_id"], how="left").fillna({c: 0 for c in C})
o = E[["ws_match_id", "ws_team_id"] + C].rename(columns={"ws_team_id": "adv", **{c: c + "_c" for c in C}})
E = E.merge(E[["ws_match_id", "ws_team_id"]].rename(columns={"ws_team_id": "adv"}), on="ws_match_id")
E = E[(E.adv != E.ws_team_id) & (E.season != "2026-2027")].merge(o, on=["ws_match_id", "adv"]).sort_values(["competition", "season", "team", "match_date"])
for c in C:
    P = np.array([probas(x, z) for x, z in zip(E[c], E[c + "_c"])]); E["xp_" + c] = 3 * P[:, 0] + P[:, 1]
G = ["competition", "season", "team"]
E["moitie"] = E.groupby(G).cumcount() < E.groupby(G).points.transform("size") // 2
w(); w("## 4. Points attendus (Poisson)"); w()
for titre, sel in [("2020-21 à 2025-26, face au vrai classement", None), ("2024-25 et 2025-26 : face à FotMob et au vrai classement", ["2024-2025", "2025-2026"])]:
    e = E if sel is None else E[E.season.isin(sel)]
    S = e.groupby(G)[["points"] + ["xp_" + c for c in C]].sum()
    H1 = e[e.moitie].groupby(G)[["points"] + ["xp_" + c for c in C]].mean(); H2 = e[~e.moitie].groupby(G).points.mean()
    w(f"### {titre} ({len(S)} équipes-saisons)"); w()
    w("| Version | Écart aux vrais points | Corrélation des rangs | Prédire la 2de moitié | Écart aux points FotMob | Écart de rang avec FotMob |"); w("|---|---|---|---|---|---|")
    for c in (C if sel else M):
        x = "xp_" + c; sp = S.groupby(level=[0, 1]).apply(lambda g: g[x].rank().corr(g.points.rank())).mean()
        fm = (f"{(S[x] - S.xp_fotmob).abs().mean():.2f} | {S.groupby(level=[0, 1]).apply(lambda g: (g[x].rank() - g.xp_fotmob.rank()).abs().mean()).mean():.2f}" if sel else "– | –")
        w(f"| {c} | {(S[x] - S.points).abs().mean():.2f} | {sp:.3f} | {np.corrcoef(H1[x], H2)[0, 1]:.3f} | {fm} |")
    w()
open("../rendus/comparaison_contraintes.md", "w").write("\n".join(L) + "\n")
T[["competition", "season", "ws_match_id", "ws_team_id", "but", "fotmob"] + M].to_csv("data/tirs_xg_contraintes.csv", index=False)
print("\n".join(L))
