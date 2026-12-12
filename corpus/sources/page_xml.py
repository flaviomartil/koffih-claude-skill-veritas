"""Source generique : un fichier XML officiel. ref = l'adresse complete."""
from commun import get, xml_texte
NOM = "xml"
def lire(r): return xml_texte(get(r["ref"])), r["ref"]
