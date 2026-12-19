"""Suisse : fedlex.admin.ch, publication officielle de la Confederation. ref = le chemin eli du recueil systematique,
ex. `cc/2022/491` (LPD, RS 235.1). La langue vient de la colonne `langue` du catalogue (fr, de, it).
Le recueil est reconsolide a chaque modification : la source interroge le point d'acces SPARQL public de Fedlex pour
trouver la consolidation applicable a la date du jour, puis lit la page HTML integrale du filestore.
Les textes de loi federaux sont exclus du droit d'auteur (art. 5 LDA) et la plateforme publie les donnees en acces ouvert."""
import json, time, urllib.parse, urllib.request
from commun import get, texte
NOM = "ch"
# "Art. 8a" en tete de ligne dans les trois langues (l'italien et l'allemand utilisent aussi l'abreviation "Art.")
REPERE = r"(?m)^Art\. (\d+\w*)\s*$"
SPARQL = "https://fedlex.data.admin.ch/sparqlendpoint"
JOLUX = "http://data.legilux.public.lu/resource/ontology/jolux#"
def sparql(q):
    corps = urllib.parse.urlencode({"query": q}).encode()
    req = urllib.request.Request(SPARQL, data=corps, headers={"Accept": "application/sparql-results+json", "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/130"})
    for n in range(3):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=120).read())["results"]["bindings"]
        except Exception:
            if n == 2: raise
            time.sleep(6 * (n + 1))
def lire(r):
    langue = r["langue"].strip()
    base = "https://fedlex.data.admin.ch/eli/" + r["ref"].strip().strip("/")
    q = f"""PREFIX jolux: <{JOLUX}>
SELECT ?c ?d WHERE {{ ?c jolux:isMemberOf <{base}> . ?c jolux:dateApplicability ?d }} ORDER BY DESC(?d)"""
    dates = [(b["c"]["value"], b["d"]["value"]) for b in sparql(q)]
    if not dates: raise ValueError("aucune consolidation trouvee pour " + base)
    aujourd = time.strftime("%Y-%m-%d")
    passees = [(c, d) for c, d in dates if d <= aujourd]
    if not passees: raise ValueError("aucune consolidation en vigueur pour " + base)
    consol = passees[0][0]
    chemin = consol.split("fedlex.data.admin.ch/eli/", 1)[1]
    nom = "fedlex-data-admin-ch-eli-" + chemin.replace("/", "-") + f"-{langue}-html.html"
    u = f"https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/{chemin}/{langue}/html/{nom}"
    officiel = f"https://www.fedlex.admin.ch/eli/{r['ref'].strip().strip('/')}/{langue}"
    return texte(get(u)), officiel
