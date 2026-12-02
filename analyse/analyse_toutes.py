# Points attendus sur toutes les saisons où l'on peut calculer des xG (2020-21 à 2026-27, 5 grands championnats) :
# xG FotMob quand la base les a (depuis 2024-25), sinon ceux de notre modèle (xg_modele.py, validé sur 2025-26 et 2026-27).
# Deux méthodes : Poisson (xPts = 3 P(victoire) + P(nul)) et xG arrondis à l'entier (plus de buts « arrondis » = 3, égalité = 1).
#   python3 xg_modele.py && python3 analyse_toutes.py -> ../rendus/resultats_toutes.md, ../rendus/site_data.json
import json
from math import exp, factorial
import numpy as np, pandas as pd

E = pd.read_csv("data/equipes_matchs_xg.csv", parse_dates=["match_date"])
E["source"] = np.where(E.xg.notna() & E.xg_against.notna(), "FotMob", "modèle")
E["xg_u"] = np.where(E.source == "FotMob", E.xg, E.xg_modele)
E["xga_u"] = np.where(E.source == "FotMob", E.xg_against, E.xg_modele_against)
LIG = {"premier-league": "Premier League", "laliga": "LaLiga", "serie-a": "Serie A", "bundesliga": "Bundesliga", "ligue-1": "Ligue 1"}
FINIES = ["2020-2021", "2021-2022", "2022-2023", "2023-2024", "2024-2025", "2025-2026"]
EN_COURS = "2026-2027"
_c = {}


def pois(l): return np.array([exp(-l) * l ** k / factorial(k) for k in range(11)])


def probas(a, b):
    k = (round(a, 4), round(b, 4))
    if k not in _c:
        M = np.outer(pois(a), pois(b)); _c[k] = (np.tril(M, -1).sum(), np.trace(M))
    return _c[k]


P = np.array([probas(a, b) for a, b in zip(E.xg_u, E.xga_u)])
E["p_v"], E["p_n"] = P[:, 0], P[:, 1]
E["poisson"] = 3 * E.p_v + E.p_n
a, b = np.floor(E.xg_u + .5), np.floor(E.xga_u + .5)        # arrondi à l'entier le plus proche (0,5 vers le haut)
E["arrondi"] = np.where(a > b, 3, np.where(a < b, 0, 1))


def classement(g):
    """Rangs : points réels (puis différence de buts, buts), points Poisson, points arrondis."""
    g = g.copy(); g["dif"] = g.bp - g.bc
    ordre = g.sort_values(["reel", "dif", "bp"], ascending=False).team.tolist()
    g["rang_reel"] = g.team.map({t: i + 1 for i, t in enumerate(ordre)})
    g["rang_poisson"] = g.poisson.rank(ascending=False, method="first").astype(int)
    g["rang_arrondi"] = g.arrondi.rank(ascending=False, method="first").astype(int)
    return g


S = (E.groupby(["competition", "season", "team"]).agg(matchs=("points", "size"), reel=("points", "sum"), poisson=("poisson", "sum"),
     arrondi=("arrondi", "sum"), bp=("goals_for", "sum"), bc=("goals_against", "sum"), xg=("xg_u", "sum"), xga=("xga_u", "sum"),
     source=("source", lambda s: s.mode()[0])).reset_index())
S = pd.concat([classement(g) for _, g in S.groupby(["competition", "season"])], ignore_index=True)
F = S[S.season.isin(FINIES)]; EF = E[E.season.isin(FINIES)]
L = []


def w(s=""): L.append(s)


def resume(e, s):
    y = np.stack([e.points == 3, e.points == 1, e.points == 0], 1).astype(float)
    pp = np.stack([e.p_v, e.p_n, 1 - e.p_v - e.p_n], 1); pa = np.stack([e.arrondi == 3, e.arrondi == 1, e.arrondi == 0], 1).astype(float)
    sp = lambda m: s.groupby(["competition", "season"]).apply(lambda g: g[m].rank().corr(g.reel.rank()), include_groups=False).mean()
    return {"matchs": int(len(e) / 2), "equipes_saisons": int(len(s)),
            "pts_match": {"reel": e.points.mean(), "poisson": e.poisson.mean(), "arrondi": e.arrondi.mean()},
            "nuls": {"reel": (e.points == 1).mean(), "poisson": e.p_n.mean(), "arrondi": (e.arrondi == 1).mean()},
            "ecart_saison": {"poisson": (s.poisson - s.reel).abs().mean(), "arrondi": (s.arrondi - s.reel).abs().mean()},
            "spearman": {"poisson": sp("poisson"), "arrondi": sp("arrondi")},
            "brier": {"poisson": ((pp - y) ** 2).sum(1).mean(), "arrondi": ((pa - y) ** 2).sum(1).mean()},
            "ratio": {"poisson": s.poisson.sum() / s.reel.sum(), "arrondi": s.arrondi.sum() / s.reel.sum()}}


R = {"toutes": resume(EF, F)}
for src in ("modèle", "FotMob"):
    R[src] = resume(EF[EF.source == src], F[F.source == src])
R["par_saison"] = {s: resume(EF[EF.season == s], F[F.season == s]) for s in FINIES}
R["par_championnat"] = {c: resume(EF[EF.competition == c], F[F.competition == c]) for c in LIG}
# prédire la 2de moitié de saison
EF = EF.sort_values(["competition", "season", "team", "match_date"])
EF["k"] = EF.groupby(["competition", "season", "team"]).cumcount(); EF["n"] = EF.groupby(["competition", "season", "team"]).k.transform("size")
H = EF[EF.k < EF.n / 2].groupby(["competition", "season", "team"])[["points", "poisson", "arrondi"]].mean().join(
    EF[EF.k >= EF.n / 2].groupby(["competition", "season", "team"]).points.mean().rename("p2"))
# le modèle d'xG suffit-il ? sur 2024-25 et 2025-26, points attendus (Poisson) avec nos xG et avec les xG de référence
_v = E[E.season.isin(["2024-2025", "2025-2026"]) & E.xg.notna() & E.xg_against.notna()].copy()
_v["p_ref"] = [3 * probas(x, y)[0] + probas(x, y)[1] for x, y in zip(_v.xg, _v.xg_against)]
_v["p_mod"] = [3 * probas(x, y)[0] + probas(x, y)[1] for x, y in zip(_v.xg_modele, _v.xg_modele_against)]
_t = _v.groupby(["competition", "season", "team"])[["points", "p_ref", "p_mod"]].sum()
R["robustesse"] = {"matchs": int(len(_v) / 2), "corr_match": float(np.corrcoef(_v.p_mod, _v.p_ref)[0, 1]),
    "corr_saison": float(np.corrcoef(_t.p_mod, _t.p_ref)[0, 1]), "ecart_saison": float((_t.p_mod - _t.p_ref).abs().mean()),
    "ecart_rang": float(_t.groupby(level=[0, 1]).apply(lambda g: (g.p_mod.rank(ascending=False) - g.p_ref.rank(ascending=False)).abs().mean()).mean()),
    "ecart_reel_ref": float((_t.p_ref - _t.points).abs().mean()), "ecart_reel_mod": float((_t.p_mod - _t.points).abs().mean())}
R["prediction"] = {c: {"correlation": float(np.corrcoef(H[c], H.p2)[0, 1]), "ecart": float((H[c] - H.p2).abs().mean())} for c in ("points", "poisson", "arrondi")}

# grille pour les filtres de la page : championnat (« tous » ou un seul) x saison (« toutes » les terminées ou une seule)
def prediction(e):
    e = e.sort_values(["competition", "season", "team", "match_date"]).copy()
    e["k"] = e.groupby(["competition", "season", "team"]).cumcount(); e["n"] = e.groupby(["competition", "season", "team"]).k.transform("size")
    h = e[e.k < e.n / 2].groupby(["competition", "season", "team"])[["points", "poisson", "arrondi"]].mean().join(
        e[e.k >= e.n / 2].groupby(["competition", "season", "team"]).points.mean().rename("p2"))
    return {c: {"correlation": float(np.corrcoef(h[c], h.p2)[0, 1]), "ecart": float((h[c] - h.p2).abs().mean())} for c in ("points", "poisson", "arrondi")}


GRILLE = {}
for c in ["tous"] + list(LIG):
    for s_ in ["toutes"] + FINIES + [EN_COURS]:
        e = E[(E.competition == c) if c != "tous" else E.competition.notna()]
        e = e[e.season.isin(FINIES)] if s_ == "toutes" else e[e.season == s_]
        if e.empty: continue
        st = S[S.set_index(["competition", "season", "team"]).index.isin(e.set_index(["competition", "season", "team"]).index)]
        g = resume(e, st); g["prediction"] = prediction(e) if s_ != EN_COURS else None
        GRILLE[f"{c}|{s_}"] = g
f = lambda x: f"{x:.3f}"
w("# Poisson contre xG arrondis : toutes les saisons (2020-21 à 2025-26)"); w()
for k in ("toutes", "modèle", "FotMob"):
    r = R[k]
    w(f"## {k} — {r['matchs']} matchs, {r['equipes_saisons']} équipes-saisons"); w()
    w("| | Réel | Poisson | Arrondi |"); w("|---|---|---|---|")
    w(f"| Points par match | {f(r['pts_match']['reel'])} | {f(r['pts_match']['poisson'])} | {f(r['pts_match']['arrondi'])} |")
    w(f"| Nuls | {r['nuls']['reel']:.1%} | {r['nuls']['poisson']:.1%} | {r['nuls']['arrondi']:.1%} |")
    w(f"| Écart moyen sur une saison | – | {r['ecart_saison']['poisson']:.1f} | {r['ecart_saison']['arrondi']:.1f} |")
    w(f"| Corrélation des classements | – | {f(r['spearman']['poisson'])} | {f(r['spearman']['arrondi'])} |")
    w(f"| Brier | – | {f(r['brier']['poisson'])} | {f(r['brier']['arrondi'])} |")
    w(f"| Points attendus / réels | – | {f(r['ratio']['poisson'])} | {f(r['ratio']['arrondi'])} |"); w()
w("## Par saison (écart moyen sur une saison, Poisson / arrondi)"); w()
for s, r in R["par_saison"].items(): w(f"- {s} : {r['ecart_saison']['poisson']:.1f} / {r['ecart_saison']['arrondi']:.1f} ; classement {r['spearman']['poisson']:.3f} / {r['spearman']['arrondi']:.3f}")
w(); w("## Par championnat"); w()
for c, r in R["par_championnat"].items(): w(f"- {LIG[c]} : {r['ecart_saison']['poisson']:.1f} / {r['ecart_saison']['arrondi']:.1f} ; classement {r['spearman']['poisson']:.3f} / {r['spearman']['arrondi']:.3f}")
w(); w("## Prédire la seconde moitié"); w()
for c, r in R["prediction"].items(): w(f"- {c} : corrélation {r['correlation']:.3f}, écart {r['ecart']:.3f}")
F2 = F.assign(e=F.reel - F.poisson)
w(); w("## Plus gros écarts (réel - Poisson), saisons terminées"); w()
for _, r in pd.concat([F2.nlargest(8, "e"), F2.nsmallest(8, "e")]).iterrows():
    w(f"- {r.season} {LIG[r.competition]} {r.team} : {r.reel} réels, {r.poisson:.1f} Poisson ({r.e:+.1f}), {r.arrondi} arrondi ; rangs {r.rang_reel} / {r.rang_poisson} / {r.rang_arrondi} ({r.source})")
open("../rendus/resultats_toutes.md", "w").write("\n".join(L) + "\n")


def nettoie(o):
    if isinstance(o, dict): return {k: nettoie(v) for k, v in o.items()}
    if isinstance(o, (np.floating, float)): return round(float(o), 4)
    if isinstance(o, (np.integer,)): return int(o)
    return o


tab = {}
for (c, s), g in S.groupby(["competition", "season"]):
    g = g.sort_values("rang_reel")
    tab.setdefault(c, {})[s] = [[r.team, int(r.matchs), int(r.reel), round(float(r.poisson), 1), int(r.arrondi), int(r.rang_reel),
                                 int(r.rang_poisson), int(r.rang_arrondi), round(float(r.xg), 1), round(float(r.xga), 1), int(r.bp), int(r.bc)]
                                for r in g.itertuples()]
# la page ne montre que les saisons terminées (demandé le 02/12/2026) : la saison en cours reste dans les calculs, pas sur la page
tab = {c: {s: v for s, v in d.items() if s != EN_COURS} for c, d in tab.items()}
GRILLE_SITE = {k: v for k, v in GRILLE.items() if not k.endswith("|" + EN_COURS)}
# la page ne nomme pas les sources des xG (demandé le 02/12/2026) : ni « source », ni résumés par source
R_SITE = {k: v for k, v in R.items() if k not in ("modèle", "FotMob")}
site = {"ligues": LIG, "saisons": FINIES, "en_cours": None, "tableaux": tab, "resume": nettoie(R_SITE), "grille": nettoie(GRILLE_SITE)}
json.dump(site, open("../rendus/site_data.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("\n".join(L))

# ── version GitHub (demandé le 02/12/2026) : seulement les 3 dernières saisons terminées de Ligue 1 ──
import os
GH = "../rendus/ligue1_3_saisons/"; os.makedirs(GH, exist_ok=True)
TROIS = FINIES[-3:]
e3 = E[(E.competition == "ligue-1") & E.season.isin(TROIS)]
s3 = S[(S.competition == "ligue-1") & S.season.isin(TROIS)]
r3 = resume(e3, s3); r3["prediction"] = prediction(e3)
s3.assign(poisson=s3.poisson.round(1), xg=s3.xg.round(1), xga=s3.xga.round(1))[
    ["season", "team", "matchs", "reel", "poisson", "arrondi", "rang_reel", "rang_poisson", "rang_arrondi", "bp", "bc", "xg", "xga", "source"]
].sort_values(["season", "rang_reel"]).to_csv(GH + "classements.csv", index=False)
par = {s: resume(e3[e3.season == s], s3[s3.season == s]) for s in TROIS}
M = ["# Ligue 1, " + ", ".join(TROIS) + " : Poisson contre xG arrondis à l'entier", "",
     f"{r3['matchs']} matchs, {r3['equipes_saisons']} équipes-saisons. xG arrondis : à l'entier le plus proche.", "",
     "| | Réel | Poisson | xG arrondis |", "|---|---|---|---|",
     f"| Points par match | {r3['pts_match']['reel']:.3f} | {r3['pts_match']['poisson']:.3f} | {r3['pts_match']['arrondi']:.3f} |",
     f"| Matchs nuls | {r3['nuls']['reel']:.1%} | {r3['nuls']['poisson']:.1%} | {r3['nuls']['arrondi']:.1%} |",
     f"| Écart moyen avec les points réels, sur une saison | – | {r3['ecart_saison']['poisson']:.1f} | {r3['ecart_saison']['arrondi']:.1f} |",
     f"| Corrélation avec le vrai classement | – | {r3['spearman']['poisson']:.3f} | {r3['spearman']['arrondi']:.3f} |",
     f"| Points attendus / réels | – | {r3['ratio']['poisson']:.3f} | {r3['ratio']['arrondi']:.3f} |",
     f"| Prédire la 2de moitié de saison (corrélation ; points réels : {r3['prediction']['points']['correlation']:.3f}) | – | {r3['prediction']['poisson']['correlation']:.3f} | {r3['prediction']['arrondi']['correlation']:.3f} |",
     "", "Par saison (écart moyen sur une saison, Poisson / xG arrondis ; corrélation avec le vrai classement) :", ""]
M += [f"- {s} : {r['ecart_saison']['poisson']:.1f} / {r['ecart_saison']['arrondi']:.1f} ; {r['spearman']['poisson']:.3f} / {r['spearman']['arrondi']:.3f}" for s, r in par.items()]
open(GH + "resultats.md", "w").write("\n".join(M) + "\n")
print("\n".join(M))
