"""Royaume-Uni : legislation.gov.uk, XML sans cle. ref = ukpga/2018/12"""
from commun import get, xml_texte
NOM = "uk"
def lire(r):
    u = f"https://www.legislation.gov.uk/{r['ref']}/data.xml"; return xml_texte(get(u)), f"https://www.legislation.gov.uk/{r['ref']}"
