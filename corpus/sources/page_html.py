"""Source generique : une page HTML officielle. ref = l'adresse complete. Suffit pour beaucoup de pays : aucun code a ecrire,
une ligne de catalogue. Le site doit etre la publication officielle du texte et en autoriser la reutilisation."""
from commun import get, texte
NOM = "html"
def lire(r): return texte(get(r["ref"])), r["ref"]
