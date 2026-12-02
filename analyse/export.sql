-- Les trois exports qui alimentent l'étude (base foot DuckDB : schémas b_intermediate et c_marts du projet dbt foot_db).
-- Données WhoScored (tirs) et FotMob (xG) : non publiées dans ce dépôt, à reconstruire avec une base équivalente.
-- duckdb -readonly foot.duckdb -csv -c "<requête>" > analyse/data/<fichier>.csv

-- data/tirs.csv : chaque tir des 5 grands championnats (buts contre son camp exclus), positions en mètres (105 x 68)
select m.competition, m.season, e.ws_match_id, e.ws_team_id, e.x, e.y, e.shot_distance, e.is_header::int as is_header,
       e.is_penalty::int as is_penalty, e.situation, (e.type = 'Goal')::int as but, e.xg
from b_intermediate.int_event as e join b_intermediate.int_match as m using (ws_match_id)
where e.is_shot and not coalesce(e.is_own_goal, false)
  and m.competition in ('premier-league', 'laliga', 'serie-a', 'bundesliga', 'ligue-1');

-- data/equipes_matchs.csv : une ligne par équipe et par match (score, points, xG FotMob quand ils existent)
select ws_match_id, competition, season, match_date, side, ws_team_id, team, opponent, goals_for, goals_against, points, xg, xg_against
from c_marts.fct_team_match
where competition in ('premier-league', 'laliga', 'serie-a', 'bundesliga', 'ligue-1');

-- data/logos_equipes.csv : logo FotMob de chaque équipe
select distinct f.ws_team_id, f.team, t.fm_team_id, t.logo
from c_marts.fct_team_match as f join b_intermediate.int_team as t on f.ws_team_id = t.ws_team_id
where f.competition in ('premier-league', 'laliga', 'serie-a', 'bundesliga', 'ligue-1') and f.season >= '2020-2021';
