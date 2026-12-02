# La page pour le site EN LIGNE (copie locale : site/enligne/, récupérée du serveur), en français et en anglais, version
# sombre et version claire « papier » : coquilles de projet/penaltys/ (en-tête « Data Workers / Projets », bouton FR / EN,
# pied de page), contenu et script de page_modele.html (traduits par traduction_en.py), données intégrées.
# Ajoute aussi la carte du projet dans l'index (projet/) et la liste (projet/liste/) de chaque langue et de chaque thème.
#   python3 build_page_enligne.py   (après analyse_toutes.py ; build_page.py prépare data/logos/)
import json, os, re, shutil, unicodedata
import pandas as pd
import traduction_en as T

EN = os.environ.get("DW_ENLIGNE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../site/enligne"))
NOM = "points-attendus"
TXT = {"fr": dict(titre="Points attendus : Poisson ou xG arrondis | Data Workers",
                  desc="10 734 matchs des 5 grands championnats depuis 2020-21 : deux façons de transformer les xG en points attendus, loi de Poisson ou xG arrondis, comparées au vrai classement.",
                  carte_titre="Points attendus : Poisson ou xG arrondis ?",
                  carte=("Deux façons de transformer les xG d'un match en points : la loi de Poisson ou les xG arrondis. Comparées au vrai "
                         "classement sur 10 734 matchs des 5 grands championnats depuis 2020-21, avec notre propre modèle d'xG pour les "
                         "saisons les plus anciennes, et des filtres par championnat et par saison."),
                  kind="Data visualisation · Football", tags=["xG et points attendus", "Loi de Poisson", "Modèle d'xG", "Classements interactifs"],
                  go="Voir le comparatif →", voir="Voir le projet →", sport="Sport", lignee="← dans la lignée de",
                  aria="Vrai classement et classement selon les points attendus, équipe par équipe", pied="Calculs et modèle d'xG : Data Workers"),
       "en": dict(titre=T.TITRE, desc=T.DESC, carte_titre="Expected points: Poisson or rounded xG?", carte=T.CARTE,
                  kind="Data visualisation · Football", tags=["xG and expected points", "Poisson distribution", "xG model", "Interactive tables"],
                  go="See the comparison →", voir="See the project →", sport="Sport", lignee="← following",
                  aria="Real table and table by expected points, team by team", pied="Calculations and xG model: Data Workers")}
modele = open("page_modele.html", encoding="utf-8").read()
mon_css = modele.split("/*__CSS_CHARTE__*/", 1)[1].split("</style>", 1)[0]
contenu = modele.split('<nav class="dwtop"', 1)[1].split("</nav>", 1)[1].split("</main>", 1)[0]
contenu = re.sub(r'\s*<button class="theme" id="theme"[^>]*></button>', "", contenu)       # le thème = deux pages
script = modele.split("<script>", 1)[1].split("</script>", 1)[0]
script = script.split("// ── thème ──")[0] + "tout();\n"
manque = T.manquants(contenu + script)
assert not manque, f"traduction_en.py : textes introuvables dans page_modele.html : {manque}"
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()).strip("-")
os.makedirs(f"{EN}/projet/{NOM}/logos", exist_ok=True); LOGOS = {}
for t in pd.read_csv("data/logos_equipes.csv").team:
    f = f"data/logos/{slug(t)}.png"
    if os.path.exists(f): shutil.copy(f, f"{EN}/projet/{NOM}/logos/{slug(t)}.png"); LOGOS[t] = f"/projet/{NOM}/logos/{slug(t)}.png"
donnees = lambda s: (s.replace("/*__DATA__*/null", open("../rendus/site_data.json", encoding="utf-8").read())
                      .replace("/*__VAL__*/null", open("../rendus/validation.json", encoding="utf-8").read())
                      .replace("/*__LOGOS__*/null", json.dumps(LOGOS, ensure_ascii=False)))
url = lambda lg, clair, nom=NOM: f"{'/en' if lg == 'en' else ''}/projet/{nom}/{'clair/' if clair else ''}"

for lg in ("fr", "en"):
    t = TXT[lg]; c_html, c_js = (contenu, script) if lg == "fr" else (T.traduit(contenu), T.traduit(script))
    for clair in (False, True):
        coq = open(f"{EN}{url(lg, clair, 'penaltys')}index.html", encoding="utf-8").read()
        ici, autre_lg, autre_theme = url(lg, clair), url("en" if lg == "fr" else "fr", clair), url(lg, not clair)
        tete = coq.split("<style", 1)[0]
        tete = re.sub(r"<title>.*?</title>", f"<title>{t['titre']}</title>", tete, flags=re.S)
        tete = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{t["desc"]}">', tete)
        tete = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://www.data-workers.com{ici}">', tete)
        tete = re.sub(r'<link rel="alternate" hreflang="fr" href="[^"]*">', f'<link rel="alternate" hreflang="fr" href="https://www.data-workers.com{url("fr", clair)}">', tete)
        tete = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', f'<link rel="alternate" hreflang="en" href="https://www.data-workers.com{url("en", clair)}">', tete)
        styles = "".join(re.findall(r"<style[^>]*>.*?</style>", coq.split("</head>", 1)[0], re.S))
        corps = coq.split("<body>", 1)[1]
        fond = re.search(r'<div class="bg".*?</div>', corps, re.S).group(0)
        langue = re.search(r'<a class="lang-switch"[^>]*>.*?</a>', corps, re.S).group(0)
        langue = re.sub(r'href="[^"]*"', f'href="{autre_lg}"', langue, count=1)
        nav = re.search(r'<nav class="sitenav">.*?</nav>', corps, re.S).group(0)
        nav = re.sub(r'(<a class="switch theme-switch" href=")[^"]*(")', rf'\g<1>{autre_theme}\g<2>', nav)
        pied = re.search(r'<footer class="sitefoot">.*?</footer>', corps, re.S).group(0)
        pied = re.sub(r"(Données|Data) WhoScored × FotMob", t["pied"], pied)              # pas de source de données nommée (02/12/2026)
        page = (tete + styles + f"<style>{mon_css}</style>\n</head>\n<body>\n{fond}\n{langue}\n<main>\n{nav}\n{c_html}</main>\n{pied}\n"
                f"<script>{donnees(c_js)}</script>\n</body>\n</html>\n")
        os.makedirs(f"{EN}{ici}", exist_ok=True); open(f"{EN}{ici}index.html", "w", encoding="utf-8").write(page)
        print(f"{ici} : {len(page) // 1024} Ko")

    # cartes : index (projet/) et liste (projet/liste/) de cette langue, version sombre et claire
    for clair in (False, True):
        c = "clair/" if clair else ""; base = "/en" if lg == "en" else ""; img = f"/projet/assets/{NOM}{'_clair' if clair else ''}.jpg"
        f = f"{EN}{base}/projet/{c}index.html"
        if os.path.exists(f):
            s = open(f, encoding="utf-8").read()
            i = s.find(f'<article class="carte" id="p-sport-football-{NOM}"')
            if i >= 0: s = s[:i] + s[s.find("</article>", i) + len("</article>"):]
            if True:
                ref = s.find('<article class="carte" id="p-sport-football-xt-ligue1"')
                if ref < 0: ref = s.find('<article class="carte" id="p-sport-football-penaltys"')
                fin = s.find("</article>", ref) + len("</article>"); bloc = s[ref:fin]
                fil = re.search(r'--fil:(#[0-9a-fA-F]+)', bloc).group(1); ico = re.search(r'<svg class="ico".*?</svg>', bloc, re.S).group(0)
                h3 = re.search(r"<h3>(.*?)</h3>", bloc).group(1); ancre = re.search(r'id="([^"]+)"', bloc).group(1)
                carte = (f'<article class="carte" id="p-sport-football-{NOM}" style="--fil:{fil}"><div class="img" style="background-image:url(\'{img}\')"><span class="an">2026</span></div>'
                         f'<div class="corps"><span class="fil">{ico}{t["sport"]}</span><h3>{t["carte_titre"]}</h3><p>{t["carte"]}</p>'
                         f'<div class="liens"><span>{t["lignee"]} <a href="#{ancre}">{h3}</a> (2026)</span></div>'
                         f'<a class="voir" href="{url(lg, clair)}">{t["voir"]}</a></div></article>')
                s = s[:fin] + carte + s[fin:]; open(f, "w", encoding="utf-8").write(s); print("carte ajoutée :", f[len(EN):])
        f = f"{EN}{base}/projet/liste/{c}index.html"
        if os.path.exists(f):
            s = open(f, encoding="utf-8").read()
            i = s.find(f'<a class="card" href="{url(lg, clair)}">')
            if i >= 0: s = s[:i] + s[s.find("</a>\n    ", i) + len("</a>\n    "):]
            if True:
                ref = s.find(f'<a class="card" href="{url(lg, clair, "penaltys")}"')
                tags = "".join(f"<span>{x}</span>" for x in t["tags"])
                carte = (f'<a class="card" href="{url(lg, clair)}">\n      <div class="thumb" style="background-image:url(\'{img}\')" role="img" aria-label="{t["aria"]}"></div>\n'
                         f'      <div class="body">\n        <span class="kind">{t["kind"]}</span>\n        <h2>{t["carte_titre"]}</h2>\n        <p>{t["carte"]}</p>\n'
                         f'        <div class="tags">{tags}</div>\n        <span class="go">{t["go"]}</span>\n      </div>\n    </a>\n    ')
                s = s[:ref] + carte + s[ref:]; open(f, "w", encoding="utf-8").write(s); print("carte ajoutée :", f[len(EN):])
