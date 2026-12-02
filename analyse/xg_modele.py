# Modèle d'xG pour les saisons sans xG dans la base (2020-21 à 2023-24), entraîné sur les tirs de 2024-25 et validé sur
# 2025-26 et 2026-27 (jamais vus) contre les buts réels et contre les xG FotMob.
# Régression logistique (numpy, méthode de Newton, légère régularisation L2) sur des caractéristiques stables d'une saison
# à l'autre : distance, angle de tir, en-tête, type de phase (jeu, corner, coup franc direct, autre coup de pied arrêté,
# touche). Pas d'« occasion franche » ni de « contre-attaque » : leur étiquetage Opta change avec les saisons (16 % puis
# 18 % des tirs pour la première, 3 % puis 8 % pour la seconde) et fausserait les anciennes saisons.
# Penaltys : le taux de réussite des penaltys de la saison d'entraînement.
#   python3 xg_modele.py  -> data/tirs_xg.csv (xg_modele par tir), ../rendus/validation_modele.md, ../rendus/validation.json
import json
import numpy as np, pandas as pd

T = pd.read_csv("data/tirs.csv")
T = T[T.x.notna() & T.y.notna()].copy()
L = []


def w(s=""): L.append(s)


def caracteristiques(t):
    dx = (105 - t.x).clip(lower=.5); dy = (t.y - 34).abs()
    d = np.hypot(dx, dy)
    # angle sous lequel le tireur voit le but (7,32 m entre les poteaux)
    ang = np.arctan2(7.32 * dx, dx ** 2 + dy ** 2 - 3.66 ** 2); ang = np.where(ang < 0, ang + np.pi, ang)
    s = t.situation.fillna("RegularPlay")
    X = pd.DataFrame({
        "constante": 1.0, "distance": d, "log_distance": np.log(d), "angle": ang, "angle2": ang ** 2,
        "tete": t.is_header, "tete_distance": t.is_header * d,
        "corner": (s == "FromCorner").astype(float), "coup_franc_direct": (s == "FreeKick").astype(float),
        "autre_cpa": (s == "SetPiece").astype(float), "touche": (s == "ThrowInSetPiece").astype(float)})
    return X


def ajuste(X, y, l2=1e-3, it=50):
    """Régression logistique par la méthode de Newton (moindres carrés repondérés)."""
    b = np.zeros(X.shape[1]); A = X.values
    for _ in range(it):
        p = 1 / (1 + np.exp(-A @ b)); W = p * (1 - p)
        H = A.T @ (A * W[:, None]) + l2 * np.eye(len(b)); g = A.T @ (y - p) - l2 * b
        pas = np.linalg.solve(H, g); b += pas
        if np.abs(pas).max() < 1e-8: break
    return b


def predit(t, b, taux_pen):
    p = 1 / (1 + np.exp(-caracteristiques(t).values @ b))
    return np.where(t.is_penalty == 1, taux_pen, p)


def logloss(y, p): p = np.clip(p, 1e-6, 1 - 1e-6); return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))


def auc(y, p):
    r = pd.Series(p).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


app = T[(T.season == "2024-2025")]
b = ajuste(caracteristiques(app[app.is_penalty == 0]), app[app.is_penalty == 0].but.values)
TAUX_PEN = app[app.is_penalty == 1].but.mean()
T["xg_modele"] = predit(T, b, TAUX_PEN)

w("# Validation du modèle d'xG"); w()
w(f"Entraînement : {len(app)} tirs de 2024-25 (5 championnats). Penaltys : {TAUX_PEN:.3f} (taux de réussite de 2024-25).")
w(); w("Coefficients :"); w()
w("| Variable | Coefficient |"); w("|---|---|")
for k, v in zip(caracteristiques(app.head(1)).columns, b): w(f"| {k} | {v:+.3f} |")
w()
# 1. tirs jamais vus, comparés à FotMob
test = T[T.season.isin(["2025-2026", "2026-2027"]) & T.xg.notna()]
y = test.but.values
w("## 1. Sur des tirs jamais vus (2025-26 et 2026-27), face à FotMob"); w()
w(f"{len(test)} tirs, {int(y.sum())} buts.")
w(); w("| | Log loss (plus bas = mieux) | Brier | AUC (plus haut = mieux) | xG totaux / buts |"); w("|---|---|---|---|---|")
for lab, p in (("Notre modèle", test.xg_modele.values), ("FotMob", test.xg.values)):
    w(f"| {lab} | {logloss(y, p):.4f} | {np.mean((p - y) ** 2):.4f} | {auc(y, p):.3f} | {p.sum() / y.sum():.3f} |")
w(f"| Référence : même probabilité pour tous les tirs | {logloss(y, np.full(len(y), y.mean())):.4f} | {np.mean((y.mean() - y) ** 2):.4f} | 0,500 | 1,000 |")
w(); w(f"Corrélation tir par tir entre notre modèle et FotMob : {np.corrcoef(test.xg_modele, test.xg)[0, 1]:.3f}")
# 2. calibration
test = test.assign(bin=pd.cut(test.xg_modele, [0, .03, .06, .1, .15, .25, .4, .6, 1]))
cal = test.groupby("bin", observed=True).agg(n=("but", "size"), prevu=("xg_modele", "mean"), reel=("but", "mean"))
w(); w("## 2. Calibration (tirs jamais vus)"); w(); w("| xG du modèle | Tirs | xG moyen | Buts observés |"); w("|---|---|---|---|")
for k, r in cal.iterrows(): w(f"| {k} | {r.n} | {r.prevu:.3f} | {r.reel:.3f} |")
# 3. par équipe et par match (ce qui sert aux points attendus)
E = pd.read_csv("data/equipes_matchs.csv")
xe = T.groupby(["ws_match_id", "ws_team_id"]).xg_modele.sum().rename("xg_modele").reset_index()
E = E.merge(xe, on=["ws_match_id", "ws_team_id"], how="left"); E["xg_modele"] = E.xg_modele.fillna(0)
opp = E[["ws_match_id", "ws_team_id", "xg_modele"]].rename(columns={"ws_team_id": "opp_id", "xg_modele": "xg_modele_against"})
E = E.merge(E[["ws_match_id", "ws_team_id"]].rename(columns={"ws_team_id": "opp_id"}), on="ws_match_id")
E = E[E.opp_id != E.ws_team_id].merge(opp, on=["ws_match_id", "opp_id"]).drop(columns="opp_id")
v = E[E.season.isin(["2025-2026", "2026-2027"]) & E.xg.notna()]
w(); w("## 3. xG d'une équipe sur un match (jamais vus)"); w()
w(f"{len(v)} équipes-matchs. Corrélation avec FotMob : {np.corrcoef(v.xg_modele, v.xg)[0, 1]:.3f} ; "
  f"écart moyen : {(v.xg_modele - v.xg).abs().mean():.3f} xG ; corrélation avec les buts : modèle {np.corrcoef(v.xg_modele, v.goals_for)[0, 1]:.3f}, FotMob {np.corrcoef(v.xg, v.goals_for)[0, 1]:.3f}.")
# 4. stabilité par saison (y compris les saisons sans xG)
w(); w("## 4. Saison par saison : xG du modèle / buts réels (hors buts contre son camp)"); w()
w("| Saison | Tirs | Buts | xG du modèle | Rapport | xG FotMob / buts |"); w("|---|---|---|---|---|---|")
for s, g in T.groupby("season"):
    fm = f"{g.xg.sum() / g[g.xg.notna()].but.sum():.3f}" if g.xg.notna().mean() > .9 else "–"
    w(f"| {s} | {len(g)} | {g.but.sum()} | {g.xg_modele.sum():.0f} | {g.xg_modele.sum() / g.but.sum():.3f} | {fm} |")
w(); w("## 4 bis. Par championnat, saisons sans xG (2020-21 à 2023-24) : xG du modèle / buts"); w()
w("| Championnat | Rapport |"); w("|---|---|")
for c, g in T[T.season < "2024-2025"].groupby("competition"): w(f"| {c} | {g.xg_modele.sum() / g.but.sum():.3f} |")

VAL = {"tirs_test": int(len(test)), "buts_test": int(y.sum()), "tirs_app": int(len(app)),
       "modele": {"logloss": logloss(y, test.xg_modele.values), "brier": float(np.mean((test.xg_modele.values - y) ** 2)), "auc": auc(y, test.xg_modele.values), "ratio": float(test.xg_modele.sum() / y.sum())},
       "fotmob": {"logloss": logloss(y, test.xg.values), "brier": float(np.mean((test.xg.values - y) ** 2)), "auc": auc(y, test.xg.values), "ratio": float(test.xg.sum() / y.sum())},
       "corr_tir": float(np.corrcoef(test.xg_modele, test.xg)[0, 1]), "corr_equipe_match": float(np.corrcoef(v.xg_modele, v.xg)[0, 1]),
       "ecart_equipe_match": float((v.xg_modele - v.xg).abs().mean()),
       "calibration": [[str(k), int(r.n), float(r.prevu), float(r.reel)] for k, r in cal.iterrows()],
       "saisons": [[s, int(len(g)), int(g.but.sum()), float(g.xg_modele.sum() / g.but.sum())] for s, g in T.groupby("season")]}
json.dump(VAL, open("../rendus/validation.json", "w"), ensure_ascii=False)
open("../rendus/validation_modele.md", "w").write("\n".join(L) + "\n")
T[["competition", "season", "ws_match_id", "ws_team_id", "but", "xg", "xg_modele"]].to_csv("data/tirs_xg.csv", index=False)
E.to_csv("data/equipes_matchs_xg.csv", index=False)
json.dump({"coefficients": dict(zip(caracteristiques(app.head(1)).columns, map(float, b))), "taux_penalty": float(TAUX_PEN)},
          open("../rendus/modele_xg.json", "w"), indent=1)
print("\n".join(L))
