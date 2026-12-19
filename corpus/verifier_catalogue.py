"""Controle une contribution au catalogue, hors ligne par defaut.
Usage : verifier_catalogue.py                 verifie tout le catalogue (colonnes, doublons, sources, adresses, licence)
        verifier_catalogue.py --en-ligne ID   lit vraiment le texte ID et verifie longueur et articles
Sortie 0 si tout est bon, 1 sinon. Chaque probleme est une ligne `fichier:ligne  message`."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import catalogue, COLONNES
import sources
def verifier(lignes=None):
    pb, vus = [], {}
    for n, r in enumerate(lignes if lignes is not None else catalogue(), 2):
        f = r.get("_fichier", "catalogue.tsv"); ou = f"{f}:{n}"
        for c in COLONNES:
            if not (r.get(c) or "").strip(): pb.append(f"{ou}  colonne vide : {c}")
        i = r.get("id") or ""
        if not re.fullmatch(r"[a-z]{2,6}-[a-z0-9][a-z0-9-]*", i): pb.append(f"{ou}  id invalide `{i}` : prefixe pays en minuscules, tiret, nom court (ex. us-ccpa)")
        if i in vus: pb.append(f"{ou}  id en double `{i}` (deja en {vus[i]})")
        vus[i] = ou
        if r.get("source") and r["source"] not in sources.REGISTRE: pb.append(f"{ou}  source inconnue `{r['source']}` (connues : {', '.join(sorted(sources.REGISTRE))})")
        if r.get("source") in ("html", "xml") and not (r.get("ref") or "").startswith("https://"): pb.append(f"{ou}  ref doit etre une adresse https:// pour la source {r['source']}")
        if not re.fullmatch(r"[a-z]{2,3}", r.get("langue") or ""): pb.append(f"{ou}  langue attendue : code ISO a 2 ou 3 lettres")
        if f.startswith("catalogue.d") and not (r.get("licence") or "").strip(): pb.append(f"{ou}  colonne `licence` obligatoire dans catalogue.d (conditions de reutilisation, avec lien)")
    return pb
def en_ligne(i):
    r = next((x for x in catalogue() if x["id"] == i), None)
    if not r: return [f"id inconnu {i}"]
    t, u = sources.lire(r); pb = []
    if len(t) < 2000: pb.append(f"texte trop court : {len(t)} caracteres (page vide, filtre anti-robot ou mauvaise adresse ?)")
    repere = getattr(sources.MODULES.get(r["source"]), "REPERE", None)
    na = len(re.findall(repere, t)) if repere else len(re.findall(r"(?mi)^\s*(?:article|art\.|section|§)\s*\d", t))
    if na < 1: pb.append(f"{na} article reconnu : verifier que le texte est bien la loi et non un sommaire")
    print(f"{i} : {len(t.split())} mots, {na} articles, {u}"); return pb
if __name__ == "__main__":
    pb = en_ligne(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--en-ligne" else verifier()
    print("\n".join(pb) if pb else "ok"); sys.exit(1 if pb else 0)
