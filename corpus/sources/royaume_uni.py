"""Royaume-Uni : legislation.gov.uk, XML sans cle. ref = ukpga/2018/12"""
from commun import get, xml_texte
NOM = "uk"
# un article commence apres une ligne de titre : " 3 1 Texte" (article 3, alinea 1) ou " 3 Texte"
REPERE = r"(?m)^ ?[A-Za-z][^\n]*\n ?(\d+[A-Z]{0,2}) (?:1 )?\S"
def lire(r):
    u = f"https://www.legislation.gov.uk/{r['ref']}/data.xml"; return xml_texte(get(u)), f"https://www.legislation.gov.uk/{r['ref']}"
