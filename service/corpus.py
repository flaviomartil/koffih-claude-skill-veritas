"""Recherche dans le corpus de textes officiels (SQLite FTS5, bm25). Le corpus est reconstruit par corpus/fetch.py."""
import os, re, sqlite3
DB = os.environ.get("VERITAS_CORPUS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpus", "corpus.db"))
VIDE = set("dans pour avec sans sont cette comme plus nous vous leur leurs elle elles dont mais aussi entre tout tous toute quel quelle faut peut doit etre avoir fait faire que qui les des une aux the and for with that this from have".split())
EXPANSION = {"prospection": "pourriel consentement electronique CASL", "courriel": "pourriel consentement message electronique", "infolettre": "pourriel consentement desabonnement",
 "donnees": "renseignements personnels consentement", "personnelles": "renseignements personnels", "cookies": "consentement renseignements traceurs",
 "contrat": "obligations consentement clause", "consommateur": "commercant contrat consommateur", "licenciement": "congediement normes travail", "salarie": "travail employeur normes",
 "photos": "droit auteur licence", "logo": "marque commerce droit auteur", "scraping": "droit auteur renseignements personnels base donnees", "moissonnage": "droit auteur renseignements personnels",
 "intelligence": "intelligence artificielle systeme risque", "societe": "actionnaires administrateurs societe par actions", "facture": "taxe TPS TVQ fournitures"}
def chercher(q, juridictions=None, k=6, taille=1400):
    if not os.path.exists(DB): return []
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    base = [m for m in dict.fromkeys(w.lower() for w in re.findall(r"\w{4,}", q)) if m not in VIDE][:14]
    mots = list(dict.fromkeys(base + [x for m in base for x in EXPANSION.get(m, "").split()]))[:24]
    if not mots: return []
    expr = " OR ".join(f'"{m}"' for m in mots)
    where, args = "chunks MATCH ?", [expr]
    if juridictions:
        where += " AND juridiction IN (%s)" % ",".join("?" * len(juridictions)); args += list(juridictions)
    try:
        rows = c.execute(f"SELECT code,juridiction,titre,ref,url,texte,bm25(chunks) s FROM chunks WHERE {where} ORDER BY s LIMIT ?", args + [k * 6]).fetchall()
    except sqlite3.OperationalError: return []
    vus, tri = {}, []
    for r in rows:
        if vus.get(r["code"], 0) < 2: vus[r["code"]] = vus.get(r["code"], 0) + 1; tri.append(r)
    rows = tri[:k]
    lu = {r[0]: r[1] for r in c.execute("SELECT id,lu_le FROM textes")}
    return [{"code": r["code"], "juridiction": r["juridiction"], "titre": r["titre"], "ref": r["ref"], "url": r["url"],
             "lu_le": lu.get(r["code"], ""), "extrait": r["texte"][:taille]} for r in rows]
def couverture():
    if not os.path.exists(DB): return []
    c = sqlite3.connect(DB); return [dict(zip(("id","juridiction","titre","url","mots","lu_le"), r)) for r in c.execute("SELECT * FROM textes ORDER BY juridiction,id")]
