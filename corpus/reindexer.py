"""Reconstruit l'index de recherche depuis les textes deja telecharges (corpus/texte/), sans rien retelecharger.
A lancer apres une correction de l'indexeur : python3 -I corpus/reindexer.py [id ...]"""
import os, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import ICI, TXT, catalogue, indexer
ids = set(sys.argv[1:]); c = sqlite3.connect(os.path.join(ICI, "corpus.db")); n = 0
for r in catalogue():
    f = os.path.join(TXT, r["juridiction"], r["id"] + ".txt")
    if (ids and r["id"] not in ids) or not os.path.exists(f): continue
    url = (c.execute("SELECT url FROM textes WHERE id=?", (r["id"],)).fetchone() or [""])[0]
    indexer(c, r, open(f, encoding="utf-8").read(), url); c.commit(); n += 1
    avec = c.execute("SELECT COUNT(*) FROM chunks WHERE code=? AND ref!=''", (r["id"],)).fetchone()[0]; tot = c.execute("SELECT COUNT(*) FROM chunks WHERE code=?", (r["id"],)).fetchone()[0]
    print(f"{r['id']}: {avec}/{tot} fenetres avec une reference d'article")
print(n, "textes reindexes")
