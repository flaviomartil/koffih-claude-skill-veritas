"""Lois du Quebec : LegisQuebec. ref = identifiant du document, par exemple CCQ-1991 ou P-40.1"""
import re, time
from commun import get, texte
NOM = "lq"
REPERE = r"(?m)^(\d+(?:\.\d+)*)\. "           # "3.1. Toute personne..."
def NETTOYER(t):
    """Retire le menu et le pied de page du site : garde le titre (`P-39.1 - Loi sur...`) puis le texte depuis l'article 1."""
    L = t.split("\n")
    titre = next((l for l in L if re.match(r"^\S+ - \S", l)), "")
    deb = next((i for i, l in enumerate(L) if l.startswith("1. ")), 0)
    fin = next((i for i, l in enumerate(L) if i > deb and l.strip() == "Afficher les sélections"), len(L))
    return "\n".join(([titre] if titre and deb else []) + L[deb:fin]).strip()
def lire(r):
    time.sleep(3); u = f"https://www.legisquebec.gouv.qc.ca/fr/document/lc/{r['ref']}"; return NETTOYER(texte(get(u))), u
