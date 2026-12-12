"""Lois du Quebec : LegisQuebec. ref = identifiant du document, par exemple CCQ-1991 ou P-40.1"""
import time
from commun import get, texte
NOM = "lq"
def lire(r):
    time.sleep(3); u = f"https://www.legisquebec.gouv.qc.ca/fr/document/lc/{r['ref']}"; return texte(get(u)), u
