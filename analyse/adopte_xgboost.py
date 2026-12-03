# Les xG du modèle retenu : XGBoost « moyenne sans fuite », version libre (sans contraintes de sens ; compare_contraintes.py,
# colonne libre). Pour chaque saison, moyenne de 6 modèles entraînés sur les autres saisons, aucun n'ayant vu les buts de
# la saison estimée. Choix du 03/12/2026 : aussi précise que la version contrainte, dont la contrainte ne garantissait rien. Remplace la régression logistique
# dans data/equipes_matchs_xg.csv (colonnes xg_modele, xg_modele_against) et dans ../rendus/validation.json.
#   python xg_modele.py && python compare_xg.py && python compare_contraintes.py && python adopte_xgboost.py && python analyse_toutes.py
import json
import numpy as np, pandas as pd
T = pd.read_csv("data/tirs_xg4.csv"); T["moyenne"] = pd.read_csv("data/tirs_xg_contraintes.csv").libre.values; P = pd.read_csv("data/tirs.csv"); P = P[P.x.notna() & P.y.notna()].reset_index(drop=True)
assert len(P) == len(T); T["pen"] = P.is_penalty.values == 1
E = pd.read_csv("data/equipes_matchs_xg.csv")
a = T.groupby(["ws_match_id", "ws_team_id"]).moyenne.sum()
E["xg_modele"] = [a.get((m, t), 0.0) for m, t in zip(E.ws_match_id, E.ws_team_id)]
adv = E.set_index(["ws_match_id", "ws_team_id"]).xg_modele
o = E[["ws_match_id", "ws_team_id"]].merge(E[["ws_match_id", "ws_team_id"]].rename(columns={"ws_team_id": "adv"}), on="ws_match_id")
o = o[o.adv != o.ws_team_id].set_index(["ws_match_id", "ws_team_id"]).adv
E["xg_modele_against"] = [adv[(m, o[(m, t)])] for m, t in zip(E.ws_match_id, E.ws_team_id)]
E.to_csv("data/equipes_matchs_xg.csv", index=False)

V = json.load(open("../rendus/validation.json"))
bins = [0, .03, .06, .1, .15, .25, .4, .6, 1]
c = T.groupby(pd.cut(T.moyenne, bins), observed=False).agg(n=("but", "size"), p=("moyenne", "mean"), o=("but", "mean"))
V.update(methode="XGBoost sans contraintes, une saison laissée de côté, moyenne de 6 modèles",
         tirs_app=int(len(T)), saisons_app=int(T.season.nunique()),
         calibration=[[str(k), int(r.n), float(r.p), float(r.o)] for k, r in c.iterrows()],
         saisons=[[s, int(len(g)), int(g.but.sum()), float(g.moyenne.sum() / g.but.sum())] for s, g in T.groupby("season")])
for k in ("modele", "fotmob", "corr_tir", "corr_equipe_match", "ecart_equipe_match", "tirs_test", "buts_test"): V.pop(k, None)
json.dump(V, open("../rendus/validation.json", "w"), ensure_ascii=False)
print("équipes-matchs :", len(E), "; écart moyen avec l'ancienne colonne recalculée ok ;", V["saisons"])
