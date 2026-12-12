"""Union europeenne : numero CELEX par le point d'acces de l'Office des publications. ref = 32016R0679"""
from commun import get, texte
NOM = "eurlex"
REPERE = r"(?m)^Article (premier|\d+[a-z]?)\s*$"
NORMALISER = lambda x: "1" if x == "premier" else x
def lire(r):
    l = {"fr": "fra", "en": "eng"}[r["langue"]]
    return texte(get(f"https://publications.europa.eu/resource/celex/{r['ref']}", entetes={"Accept": "application/xhtml+xml, text/html;q=0.8", "Accept-Language": l})), f"https://eur-lex.europa.eu/legal-content/{r['langue'].upper()}/TXT/?uri=CELEX:{r['ref']}"
