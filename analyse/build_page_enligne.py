# La page pour le site EN LIGNE (copie locale : site/enligne/, récupérée du serveur) : coquilles de projet/penaltys/
# (version sombre et version claire « papier », en-tête « Data Workers / Projets », pied de page commun), contenu et
# script de page_modele.html, données intégrées. Ajoute aussi la carte du projet dans projet/ et projet/liste/ (x2 thèmes).
#   python3 build_page_enligne.py   (après analyse_toutes.py et build_page.py, qui prépare data/logos/)
import json, os, re, shutil, unicodedata
import pandas as pd

EN = os.environ.get("DW_ENLIGNE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../site/enligne"))
NOM = "points-attendus"; URL = f"/projet/{NOM}/"
TITRE = "Points attendus : Poisson ou xG arrondis | Data Workers"
DESC = ("10 734 matchs des 5 grands championnats depuis 2020-21 : deux façons de transformer les xG en points attendus, "
        "loi de Poisson ou xG arrondis, comparées au vrai classement.")
modele = open("page_modele.html", encoding="utf-8").read()
mon_css = modele.split("/*__CSS_CHARTE__*/", 1)[1].split("</style>", 1)[0]
contenu = modele.split('<nav class="dwtop"', 1)[1].split("</nav>", 1)[1].split("</main>", 1)[0]
contenu = re.sub(r'\s*<button class="theme" id="theme"[^>]*></button>', "", contenu)       # le thème = deux pages
script = modele.split("<script>", 1)[1].split("</script>", 1)[0]
script = script.split("// ── thème ──")[0] + "tout();\n"
script = script.replace("/*__DATA__*/null", open("../rendus/site_data.json", encoding="utf-8").read())
script = script.replace("/*__VAL__*/null", open("../rendus/validation.json", encoding="utf-8").read())
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()).strip("-")
os.makedirs(f"{EN}{URL}logos", exist_ok=True); LOGOS = {}
for t in pd.read_csv("data/logos_equipes.csv").team:
    f = f"data/logos/{slug(t)}.png"
    if os.path.exists(f): shutil.copy(f, f"{EN}{URL}logos/{slug(t)}.png"); LOGOS[t] = f"{URL}logos/{slug(t)}.png"
script = script.replace("/*__LOGOS__*/null", json.dumps(LOGOS, ensure_ascii=False))

for clair in (False, True):
    coq = open(f"{EN}/projet/penaltys/{'clair/' if clair else ''}index.html", encoding="utf-8").read()
    ici = URL + ("clair/" if clair else "")
    tete = coq.split("<style", 1)[0]
    tete = re.sub(r"<title>.*?</title>", f"<title>{TITRE}</title>", tete, flags=re.S)
    tete = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', tete)
    tete = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://www.data-workers.com{ici}">', tete)
    tete = re.sub(r'<link rel="alternate" hreflang="fr" href="[^"]*">', f'<link rel="alternate" hreflang="fr" href="https://www.data-workers.com{ici}">', tete)
    tete = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">\n?', "", tete)          # pas encore de version anglaise
    styles = "".join(re.findall(r"<style[^>]*>.*?</style>", coq.split("</head>", 1)[0], re.S))
    corps = coq.split("<body>", 1)[1]
    fond = re.search(r'<div class="bg".*?</div>', corps, re.S).group(0)
    nav = re.search(r'<nav class="sitenav">.*?</nav>', corps, re.S).group(0)
    nav = nav.replace(f'href="/projet/penaltys/{"" if clair else "clair/"}"', f'href="{URL}{"" if clair else "clair/"}"')
    pied = re.search(r'<footer class="sitefoot">.*?</footer>', corps, re.S).group(0)
    pied = pied.replace("Données WhoScored × FotMob", "Données WhoScored × FotMob · modèle d'xG Data Workers")
    page = (tete + styles + f"<style>{mon_css}</style>\n</head>\n<body>\n{fond}\n<main>\n{nav}\n{contenu}</main>\n{pied}\n<script>{script}</script>\n</body>\n</html>\n")
    os.makedirs(f"{EN}{ici}", exist_ok=True); open(f"{EN}{ici}index.html", "w", encoding="utf-8").write(page)
    print(f"{EN}{ici}index.html", len(page) // 1024, "Ko")

# cartes du projet : index des projets (projet/) et liste (projet/liste/), version sombre et version claire
RESUME = ("Deux façons de transformer les xG d'un match en points : la loi de Poisson ou les xG arrondis. Comparées au vrai "
          "classement sur 10 734 matchs des 5 grands championnats depuis 2020-21, avec notre propre modèle d'xG pour les "
          "saisons qui n'en ont pas, et des filtres par championnat et par saison.")
for clair in (False, True):
    c = "clair/" if clair else ""; img = f"/projet/assets/{NOM}{'_clair' if clair else ''}.jpg"
    f = f"{EN}/projet/{c}index.html"; s = open(f, encoding="utf-8").read()
    if f'id="p-sport-football-{NOM}"' not in s:
        ref = s.find('<article class="carte" id="p-sport-football-xt-ligue1"'); fin = s.find("</article>", ref) + len("</article>")
        fil = re.search(r'--fil:(#[0-9a-fA-F]+)', s[ref:fin]).group(1); ico = re.search(r'<svg class="ico".*?</svg>', s[ref:fin], re.S).group(0)
        carte = (f'<article class="carte" id="p-sport-football-{NOM}" style="--fil:{fil}"><div class="img" style="background-image:url(\'{img}\')"><span class="an">2026</span></div>'
                 f'<div class="corps"><span class="fil">{ico}Sport</span><h3>Points attendus : Poisson ou xG arrondis ?</h3><p>{RESUME}</p>'
                 f'<div class="liens"><span>← dans la lignée de <a href="#p-sport-football-xt-ligue1">Qui crée le danger en Ligue 1 ?</a> (2026)</span></div>'
                 f'<a class="voir" href="{URL}{c}">Voir le projet →</a></div></article>')
        s = s[:fin] + carte + s[fin:]; open(f, "w", encoding="utf-8").write(s); print("carte ajoutée :", f)
    f = f"{EN}/projet/liste/{c}index.html"; s = open(f, encoding="utf-8").read()
    if f'href="{URL}{c}"' not in s:
        ref = s.find('<a class="card" href="/projet/penaltys/' + c + '"')
        carte = (f'<a class="card" href="{URL}{c}">\n      <div class="thumb" style="background-image:url(\'{img}\')" role="img" aria-label="Vrai classement et classement selon les points attendus, équipe par équipe"></div>\n'
                 f'      <div class="body">\n        <span class="kind">Data visualisation · Football</span>\n        <h2>Points attendus : Poisson ou xG arrondis ?</h2>\n        <p>{RESUME}</p>\n'
                 f'        <div class="tags"><span>xG et points attendus</span><span>Loi de Poisson</span><span>Modèle d\'xG</span><span>WhoScored / FotMob</span></div>\n'
                 f'        <span class="go">Voir le comparatif →</span>\n      </div>\n    </a>\n    ')
        s = s[:ref] + carte + s[ref:]; open(f, "w", encoding="utf-8").write(s); print("carte ajoutée :", f)
