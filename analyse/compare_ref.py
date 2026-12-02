# Les xG FotMob face aux quatre modèles et aux vrais résultats, sur les mêmes matchs (saisons où FotMob couvre tout).
#   python compare_ref.py   (après compare_xg.py, qui écrit data/tirs_xg4.csv)  -> ../rendus/comparaison_fotmob.md
from math import exp, factorial
import numpy as np, pandas as pd
T = pd.read_csv("data/tirs_xg4.csv").rename(columns={"xg": "fotmob"})
M = ["fotmob", "logistique", "loso", "moyenne", "bagging"]
E = pd.read_csv("data/equipes_matchs.csv")
SAI = ["2024-2025", "2025-2026"]
L = []
def w(x=""): L.append(x)
def ll(y, p): p = np.clip(p, 1e-6, 1 - 1e-6); return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
def auc(y, p):
    r = pd.Series(p).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
def pois(l): return np.array([exp(-l) * l ** k / factorial(k) for k in range(11)])
def probas(a, b):
    X = np.outer(pois(a), pois(b)); return np.tril(X, -1).sum(), np.trace(X), np.triu(X, 1).sum()

for titre, sel in [("2024-25 et 2025-26", SAI), ("2025-26 seule (aucun modèle n'a vu ses buts)", ["2025-2026"]),
                   ("2026-27 en cours (aucun modèle n'a vu ses buts)", ["2026-2027"])]:
    t = T[T.season.isin(sel) & T.fotmob.notna()]; y = t.but.values
    w(f"## {titre}"); w()
    w(f"### Tir par tir ({len(t):,} tirs)".replace(",", " ")); w()
    w("| Source | Log loss | Brier | AUC | xG / buts |"); w("|---|---|---|---|---|")
    for m in M: w(f"| {m} | {ll(y, t[m].values):.4f} | {np.mean((t[m].values - y) ** 2):.4f} | {auc(y, t[m].values):.3f} | {t[m].sum() / y.sum():.3f} |")
    a = t.groupby(["ws_match_id", "ws_team_id"])[M].sum().reset_index()
    e = E[E.season.isin(sel)].merge(a, on=["ws_match_id", "ws_team_id"], how="left").fillna({m: 0 for m in M})
    o = e[["ws_match_id", "ws_team_id"] + M].rename(columns={"ws_team_id": "adv", **{m: m + "_c" for m in M}})
    e = e.merge(e[["ws_match_id", "ws_team_id"]].rename(columns={"ws_team_id": "adv"}), on="ws_match_id")
    e = e[e.adv != e.ws_team_id].merge(o, on=["ws_match_id", "adv"]).sort_values(["competition", "season", "team", "match_date"])
    res = np.select([e.goals_for > e.goals_against, e.goals_for == e.goals_against], [0, 1], 2)
    w(); w(f"### Match par match ({len(e) // 2:,} matchs) : buts et résultat".replace(",", " ")); w()
    w("| Source | Corrélation xG / buts (équipe-match) | Brier du résultat (V/N/D) | Log loss du résultat | Nuls prévus (réel : %.1f %%) |" % (100 * (res == 1).mean()))
    w("|---|---|---|---|---|")
    for m in M:
        P = np.array([probas(x, z) for x, z in zip(e[m], e[m + "_c"])]); e["xp_" + m] = 3 * P[:, 0] + P[:, 1]
        Y = np.eye(3)[res]
        w(f"| {m} | {np.corrcoef(e[m], e.goals_for)[0, 1]:.3f} | {np.mean(((P - Y) ** 2).sum(1)):.4f} | "
          f"{-np.mean(np.log(np.clip(P[np.arange(len(P)), res], 1e-9, 1))):.4f} | {100 * P[:, 1].mean():.1f} % |")
    S = e.groupby(["competition", "season", "team"]).agg(points=("points", "sum"), n=("points", "size"), **{"xp_" + m: ("xp_" + m, "sum") for m in M},
                                                       **{"g_" + m: ("goals_for", "sum")}) if False else \
        e.groupby(["competition", "season", "team"])[["points"] + ["xp_" + m for m in M]].sum()
    e["moitie"] = e.groupby(["competition", "season", "team"]).cumcount() < e.groupby(["competition", "season", "team"]).points.transform("size") // 2
    H1 = e[e.moitie].groupby(["competition", "season", "team"])[["points"] + ["xp_" + m for m in M]].mean()
    H2 = e[~e.moitie].groupby(["competition", "season", "team"]).points.mean()
    w(); w(f"### Sur une saison ({len(S)} équipes) : points attendus (Poisson) face aux vrais points"); w()
    w("| Source | Écart moyen (pts) | Corrélation des rangs | Prédire la 2de moitié (corrélation ; vrais points : %.3f) |" % np.corrcoef(H1.points, H2)[0, 1])
    w("|---|---|---|---|")
    for m in M:
        c = "xp_" + m; sp = S.groupby(level=[0, 1]).apply(lambda g: g[c].rank().corr(g.points.rank())).mean()
        w(f"| {m} | {(S[c] - S.points).abs().mean():.2f} | {sp:.3f} | {np.corrcoef(H1[c], H2)[0, 1]:.3f} |")
    w()
open("../rendus/comparaison_fotmob.md", "w").write("# xG FotMob, quatre modèles et vrais résultats\n\n" + "\n".join(L) + "\n")
print("\n".join(L))
