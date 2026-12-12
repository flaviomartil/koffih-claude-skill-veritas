#!/usr/bin/env python3
"""Sonde de Veritas pour un rapport quotidien : imprime un objet JSON {nom, produit, etat, sain, detail, alertes}.
Lit seulement (corpus.db, registre local), sans appel payant ni connexion distante, en moins de 60 secondes.
Dit ce que systemd ne dit pas : un texte de loi relu depuis trop longtemps, un service qui ne repond plus."""
import json, os, sqlite3, sys, urllib.request
RACINE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(RACINE, "corpus"))
import peremption
alertes = []; JOURS = int(os.environ.get("VERITAS_CORPUS_JOURS", "60"))
p = peremption.perimes(JOURS)
if p:
    jamais = [x[0] for x in p if x[3] is None]; vieux = [x for x in p if x[3] is not None]
    if vieux: alertes.append(f"{len(vieux)} texte(s) de loi relu(s) depuis plus de {JOURS} jours (le plus ancien : {vieux[0][0]}, {vieux[0][4]} j) : python3 -I corpus/peremption.py")
    if jamais: alertes.append(f"{len(jamais)} texte(s) du catalogue jamais telecharge(s) : {', '.join(jamais[:5])}")
service = "non teste"
try:
    urllib.request.urlopen(f"http://127.0.0.1:{os.environ.get('VERITAS_PORT', '8471')}/", timeout=5).read(1); service = "repond"
except Exception as e:
    service = "ne repond pas"; alertes.append(f"service du registre muet : {type(e).__name__}")
n = 0
try:
    n = sqlite3.connect(os.path.join(RACINE, "corpus", "corpus.db")).execute("SELECT COUNT(*) FROM textes").fetchone()[0]
except Exception as e: alertes.append(f"corpus illisible : {type(e).__name__}")
print(json.dumps({"nom": "Veritas, corpus de lois et registre", "produit": "Veritas", "sain": not alertes,
    "etat": "corpus a jour, service actif" if not alertes else "a relire ou a reparer",
    "detail": f"{n} textes de loi, seuil de peremption {JOURS} j, service {service}", "alertes": alertes}, ensure_ascii=False))
