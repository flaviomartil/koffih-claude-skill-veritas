"""Lois federales du Canada : miroir XML de Justice Canada, recupere par git sparse-checkout. ref = fra/lois/P-8.6.xml"""
import os, subprocess
from commun import ICI, xml_texte
NOM = "jc"
REPERE = r"(?m)^ ?(\d+(?:\.\d+)*)\s*$"        # le numero d'article est seul sur sa ligne : " 4.01"
def lire(r):
    ref = r["ref"]; f = os.path.join(ICI, "brut", "jc", ref)
    if not os.path.exists(f): subprocess.run(["git", "-C", os.path.join(ICI, "brut", "jc"), "sparse-checkout", "add", ref], check=True, capture_output=True)
    return xml_texte(open(f, encoding="utf-8", errors="ignore").read()), f"https://laws-lois.justice.gc.ca/{ref.split('/',1)[0]}/{'lois' if ref.startswith('fra') else 'acts'}/{os.path.basename(ref)[:-4]}/"
