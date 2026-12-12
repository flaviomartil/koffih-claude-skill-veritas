"""Telecharge et normalise le corpus de Veritas : texte brut par texte de loi, fenetres citables, index FTS5.
Usage : fetch.py [id ...]   (sans argument : tout ce qui manque). Idempotent. Rien n'est invente : une source
injoignable est ecrite dans corpus/echecs.tsv, jamais comblee de memoire.
Les sources vivent dans corpus/sources/ (une par fichier) ; les textes dans catalogue.tsv et catalogue.d/*.tsv."""
import os, sys, sqlite3, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *          # ICI, TXT, texte, xml_texte, get, fenetres, indexer, catalogue
import sources
SEUIL_MIN = 2000              # un texte plus court que ca est un echec de lecture, pas une loi
def main(ids):
    c = sqlite3.connect(os.path.join(ICI, "corpus.db"))
    c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS chunks USING fts5(code UNINDEXED,juridiction UNINDEXED,titre UNINDEXED,ref UNINDEXED,url UNINDEXED,texte,tokenize='unicode61 remove_diacritics 2')")
    c.execute("CREATE TABLE IF NOT EXISTS textes(id TEXT PRIMARY KEY,juridiction,titre,url,mots INTEGER,lu_le)")
    echecs = open(os.path.join(ICI, "echecs.tsv"), "a")
    for r in catalogue():
        if ids and r["id"] not in ids: continue
        if not ids and (r["source"] == "legi" or c.execute("SELECT 1 FROM textes WHERE id=?", (r["id"],)).fetchone()): continue
        try:
            t, u = sources.lire(r)
            if len(t) < SEUIL_MIN: raise ValueError(f"texte trop court ({len(t)} car.)")
            os.makedirs(os.path.join(TXT, r["juridiction"]), exist_ok=True); open(os.path.join(TXT, r["juridiction"], r["id"] + ".txt"), "w").write(t)
            indexer(c, r, t, u); c.execute("INSERT OR REPLACE INTO textes VALUES(?,?,?,?,?,?)", (r["id"], r["juridiction"], r["titre"], u, len(t.split()), datetime.date.today().isoformat())); c.commit()
            print("ok", r["id"], len(t.split()), "mots")
        except Exception as e:
            print("ECHEC", r["id"], e); echecs.write(f"{datetime.date.today()}\t{r['id']}\t{e}\n"); echecs.flush()
if __name__ == "__main__": main(sys.argv[1:])
