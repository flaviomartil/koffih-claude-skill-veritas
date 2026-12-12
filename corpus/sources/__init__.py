"""Registre des sources du corpus. Une source est un module de ce dossier qui expose :
    NOM = "mon-type"                       # la valeur de la colonne `source` du catalogue
    # Facultatif dans une source : REPERE (motif a un groupe = numero d'article, mode multiligne), NORMALISER(ref), NETTOYER(texte).
def lire(r): ... return texte, url     # r est la ligne du catalogue (dict) ; rend le texte brut et l'adresse officielle
Deposer le fichier suffit : il est decouvert tout seul. Voir CONTRIBUTING.md."""
import importlib, pkgutil
REGISTRE = {}
MODULES = {}
for m in pkgutil.iter_modules(__path__):
    mod = importlib.import_module(f"{__name__}.{m.name}")
    if hasattr(mod, "NOM") and hasattr(mod, "lire"): REGISTRE[mod.NOM] = mod.lire; MODULES[mod.NOM] = mod
def lire(r):
    if r["source"] not in REGISTRE: raise ValueError("source inconnue " + r["source"])
    return REGISTRE[r["source"]](r)
