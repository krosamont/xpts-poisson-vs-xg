# Étude pour un article de blog : deux façons de transformer les xG d'un match en points attendus.
#   Poisson   : buts de chaque équipe tirés selon une loi de Poisson de moyenne ses xG (0 à 10 buts, indépendants),
#               xPts = 3 × P(victoire) + P(nul)
#   xG arrondi: xG des deux équipes arrondis au dixième ; plus haut = 3 points, égalité = 1, plus bas = 0
# Données : c_marts.fct_team_match (foot_db), 5 grands championnats, saisons 2024-25 et 2025-26 (2023-24 n'a pas d'xG
# dans la base). Une ligne par équipe et par match (data/matchs.csv).
#   python3 analyse.py   -> ../rendus/resultats.md (+ CSV)
from math import exp, factorial
import numpy as np, pandas as pd

D = pd.read_csv("data/matchs.csv", parse_dates=["match_date"])
sans = D[D.xg.isna() | D.xg_against.isna()].ws_match_id.unique()
D = D[~D.ws_match_id.isin(sans)].copy()
LIG = {"premier-league": "Premier League", "laliga": "LaLiga", "serie-a": "Serie A", "bundesliga": "Bundesliga", "ligue-1": "Ligue 1"}
OUT = "../rendus/"


def pois(l): return np.array([exp(-l) * l ** k / factorial(k) for k in range(11)])


def probas(a, b):
    M = np.outer(pois(a), pois(b)); return np.tril(M, -1).sum(), np.trace(M), np.triu(M, 1).sum()


P = np.array([probas(a, b) for a, b in zip(D.xg, D.xg_against)])
D["p_v"], D["p_n"], D["p_d"] = P[:, 0], P[:, 1], P[:, 2]
D["poisson"] = 3 * D.p_v + D.p_n
a, b = D.xg.round(1), D.xg_against.round(1)
D["arrondi"] = np.where(a > b, 3, np.where(a < b, 0, 1))
M = ["poisson", "arrondi"]
L = []


def w(s=""): L.append(s)


# 1. match par match
w("## 1. Match par match"); w()
w(f"{D.ws_match_id.nunique()} matchs ({len(sans)} sans xG retirés), {len(D)} lignes équipe-match.")
w()
w("| | Points moyens | Part de nuls | Écart moyen avec le réel | Corrélation avec le réel |")
w("|---|---|---|---|---|")
w(f"| Réel | {D.points.mean():.3f} | {(D.points == 1).mean():.1%} | – | – |")
for m in M:
    nul = f"{(D[m] == 1).mean():.1%}" if m == "arrondi" else f"{D.p_n.mean():.1%} (probabilité moyenne)"
    w(f"| {m} | {D[m].mean():.3f} | {nul} | {(D[m] - D.points).abs().mean():.3f} | {np.corrcoef(D[m], D.points)[0, 1]:.3f} |")
w()
# erreur quadratique (Brier sur 3 issues) : Poisson donne des probabilités, l'arrondi une certitude
y = np.stack([(D.points == 3), (D.points == 1), (D.points == 0)], 1).astype(float)
pa = np.stack([(D.arrondi == 3), (D.arrondi == 1), (D.arrondi == 0)], 1).astype(float)
w(f"Score de Brier (3 issues, plus bas = mieux) : Poisson {((P - y) ** 2).sum(1).mean():.3f} · arrondi {((pa - y) ** 2).sum(1).mean():.3f}")
w(f"Résultat « deviné » (issue la plus probable = issue réelle) : Poisson {(P.argmax(1) == y.argmax(1)).mean():.1%} · arrondi {(pa.argmax(1) == y.argmax(1)).mean():.1%}")
w()
# calibration de Poisson
D["bin"] = pd.cut(D.p_v, [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1])
cal = D.groupby("bin", observed=True).agg(n=("p_v", "size"), prevu=("p_v", "mean"), reel=("points", lambda s: (s == 3).mean()))
w("Calibration de Poisson (probabilité de victoire annoncée → victoires observées) :"); w()
w("| Victoire annoncée | Matchs | Annoncé | Observé |"); w("|---|---|---|---|")
for k, r in cal.iterrows(): w(f"| {k} | {r.n} | {r.prevu:.0%} | {r.reel:.0%} |")
cal_n = D.assign(bn=pd.cut(D.p_n, [0, .15, .2, .25, .3, .4])).groupby("bn", observed=True).agg(n=("p_n", "size"), prevu=("p_n", "mean"), reel=("points", lambda s: (s == 1).mean()))
w(); w("Calibration des nuls :"); w(); w("| Nul annoncé | Matchs | Annoncé | Observé |"); w("|---|---|---|---|")
for k, r in cal_n.iterrows(): w(f"| {k} | {r.n} | {r.prevu:.0%} | {r.reel:.0%} |")
w()

# 2. sur une saison
S = D.groupby(["competition", "season", "team"]).agg(matchs=("points", "size"), reel=("points", "sum"), poisson=("poisson", "sum"), arrondi=("arrondi", "sum")).reset_index()
w("## 2. Sur une saison (une ligne par équipe et par saison)"); w()
w(f"{len(S)} équipes-saisons.")
w(); w("| | Écart moyen avec les points réels | Corrélation | Corrélation des rangs (Spearman, moyenne des 10 championnats-saisons) |"); w("|---|---|---|---|")
for m in M:
    sp = S.groupby(["competition", "season"]).apply(lambda g: g[m].rank().corr(g.reel.rank()), include_groups=False).mean()
    w(f"| {m} | {(S[m] - S.reel).abs().mean():.1f} pts | {np.corrcoef(S[m], S.reel)[0, 1]:.3f} | {sp:.3f} |")
w()
w("Par championnat (écart moyen en points sur une saison, Poisson / arrondi) :"); w()
w("| Championnat | Poisson | Arrondi | Points réels par match | Points arrondi par match |"); w("|---|---|---|---|---|")
for c in LIG:
    g = S[S.competition == c]; d = D[D.competition == c]
    w(f"| {LIG[c]} | {(g.poisson - g.reel).abs().mean():.1f} | {(g.arrondi - g.reel).abs().mean():.1f} | {d.points.mean():.2f} | {d.arrondi.mean():.2f} |")
w()

# 3. prédire la seconde moitié de saison
D = D.sort_values(["competition", "season", "team", "match_date"])
D["k"] = D.groupby(["competition", "season", "team"]).cumcount(); D["n"] = D.groupby(["competition", "season", "team"]).k.transform("size")
h1, h2 = D[D.k < D.n / 2], D[D.k >= D.n / 2]
H = h1.groupby(["competition", "season", "team"])[["points", "poisson", "arrondi"]].mean().join(
    h2.groupby(["competition", "season", "team"]).points.mean().rename("points_2"))
w("## 3. Prédire la seconde moitié de saison"); w()
w("Points par match de la seconde moitié, expliqués par la première moitié (corrélation, et écart moyen en points par match) :"); w()
w("| Indicateur de la 1re moitié | Corrélation avec les points de la 2de moitié | Écart moyen |"); w("|---|---|---|")
for c, lab in (("points", "Points réels"), ("poisson", "Poisson (xPts)"), ("arrondi", "xG arrondi")):
    w(f"| {lab} | {np.corrcoef(H[c], H.points_2)[0, 1]:.3f} | {(H[c] - H.points_2).abs().mean():.3f} |")
w()

# 4. les plus gros écarts (chance / malchance) selon Poisson
S["ecart_p"] = S.reel - S.poisson; S["ecart_a"] = S.reel - S.arrondi
w("## 4. Plus gros écarts points réels - points attendus (Poisson)"); w()
w("| Saison | Championnat | Équipe | Réel | Poisson | Écart | Arrondi |"); w("|---|---|---|---|---|---|---|")
for _, r in pd.concat([S.nlargest(5, "ecart_p"), S.nsmallest(5, "ecart_p")]).iterrows():
    w(f"| {r.season} | {LIG[r.competition]} | {r.team} | {r.reel} | {r.poisson:.1f} | {r.ecart_p:+.1f} | {r.arrondi} |")
w()
w(f"Écart type de (réel - attendu) sur une saison : Poisson {S.ecart_p.std():.1f} pts · arrondi {S.ecart_a.std():.1f} pts")
w(f"Points attendus totaux / réels (tous championnats) : Poisson {S.poisson.sum() / S.reel.sum():.3f} · arrondi {S.arrondi.sum() / S.reel.sum():.3f}")

open(OUT + "resultats.md", "w").write("# Poisson contre xG arrondi : résultats\n\n" + "\n".join(L) + "\n")
S.to_csv(OUT + "equipes_saisons.csv", index=False); D.drop(columns=["bin"]).to_csv(OUT + "matchs_points_attendus.csv", index=False)
print("\n".join(L))
