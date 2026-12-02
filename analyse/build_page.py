# Construit la page du site : page_modele.html + la charte de la page des penaltys (couleurs, verre liquide, thème) +
# les données (../rendus/site_data.json, ../rendus/validation.json), intégrées : la page est autonome.
#   python3 build_page.py -> site/data-workers.com/projets/points-attendus-xg/index.html
import os, re, shutil
import pandas as pd

# dossier du site data-workers.com (la page des penaltys y fournit la charte) : $DW_SITE, sinon le dossier voisin
SITE = os.environ.get("DW_SITE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../site/data-workers.com"))
pen = open(f"{SITE}/projets/penaltys-ligue-1/index.html", encoding="utf-8").read()
css = re.search(r"<style>(.*?)</style>", pen, re.S).group(1)
# la charte : variables, base, panneaux, verre (on laisse les règles propres aux cages et à leurs pages)
lignes = css.split("\n")
debut = next(i for i, l in enumerate(lignes) if l.startswith("/* Thème Data Workers"))
fin_base = next(i for i, l in enumerate(lignes) if l.startswith(".panel{"))
verre = next(i for i, l in enumerate(lignes) if l.startswith("/* ═══ Verre liquide"))
charte = "\n".join(lignes[debut:fin_base + 1] + lignes[verre:])
html = open("page_modele.html", encoding="utf-8").read()
html = html.replace("/*__CSS_CHARTE__*/", charte)
html = html.replace("/*__DATA__*/null", open("../rendus/site_data.json", encoding="utf-8").read())
html = html.replace("/*__VAL__*/null", open("../rendus/validation.json", encoding="utf-8").read())
# logos des équipes : FotMob (int_team.logo), plus 8 identifiants FotMob vérifiés à l'œil pour les clubs des anciennes saisons
# sans logo dans la base ; les autres (Huesca, Benevento, Crotone, Dijon, Nîmes, Eibar) ont un badge avec leurs initiales
import json, subprocess, unicodedata
from io import BytesIO
from PIL import Image
VERIFIES = {"Watford": 9817, "Luton": 8346, "Sampdoria": 9882, "Granada": 7878, "Cadiz": 8385, "Almeria": 9865, "Darmstadt": 8262, "AC Ajaccio": 8576}
L_ = pd.read_csv("data/logos_equipes.csv")
for t, i in VERIFIES.items(): L_.loc[L_.team == t, "logo"] = f"https://images.fotmob.com/image_resources/logo/teamlogo/{i}.png"
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()).strip("-")
dossier = f"{SITE}/projets/points-attendus-xg/logos"; cache = "data/logos"; os.makedirs(dossier, exist_ok=True); os.makedirs(cache, exist_ok=True)
LOGOS = {}
for r in L_.dropna(subset=["logo"]).itertuples():
    if not str(r.logo).startswith("https://images.fotmob.com/"): continue   # seulement les logos FotMob
    f = f"{cache}/{slug(r.team)}.png"
    if not os.path.exists(f):
        brut = subprocess.run(["curl", "-sfL", "-A", "Mozilla/5.0", "--", r.logo], capture_output=True, check=True).stdout   # le Python du Mac n'a pas les certificats
        im = Image.open(BytesIO(brut)).convert("RGBA"); im.thumbnail((64, 64), Image.LANCZOS); im.save(f, optimize=True)
    shutil.copy(f, f"{dossier}/{slug(r.team)}.png"); LOGOS[r.team] = f"logos/{slug(r.team)}.png"
html = html.replace("/*__LOGOS__*/null", json.dumps(LOGOS, ensure_ascii=False))
out = f"{SITE}/projets/points-attendus-xg/index.html"
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write(html)
print(out, f"{len(html) // 1024} Ko")
