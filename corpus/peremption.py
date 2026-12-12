"""Dit quels textes du corpus n'ont pas ete relus depuis trop longtemps. Lit corpus.db, n'ecrit rien, ne telecharge rien.
Usage : peremption.py [--jours N] [--json]     (defaut : 60 jours, ou VERITAS_CORPUS_JOURS)
Sortie 0 si tout est recent, 1 sinon. Une loi modifiee depuis la derniere lecture reste citee dans son ancienne version
tant qu'on ne la relit pas : c'est ce que ce controle empeche de passer inapercu."""
import datetime, json, os, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import ICI, catalogue
def perimes(jours=60, aujourdhui=None):
    """[(id, juridiction, source, lu_le, age_en_jours)] des textes trop anciens, plus ceux du catalogue jamais lus."""
    auj = aujourdhui or datetime.date.today(); out = []
    base = os.path.join(ICI, "corpus.db")
    lus = dict(sqlite3.connect(base).execute("SELECT id, lu_le FROM textes").fetchall()) if os.path.exists(base) else {}
    for r in catalogue():
        lu = lus.get(r["id"])
        if not lu: out.append((r["id"], r["juridiction"], r["source"], None, None)); continue
        age = (auj - datetime.date.fromisoformat(lu)).days
        if age > jours: out.append((r["id"], r["juridiction"], r["source"], lu, age))
    return sorted(out, key=lambda x: -(x[4] if x[4] is not None else 10**6))
CONSEIL = {"legi": "python3 -I corpus/legi.py   (une archive pour toute la France ; tele-charger d'abord la nouvelle archive LEGI)",
           "jc": "git -C corpus/brut/jc pull --ff-only && python3 -I corpus/fetch.py <id>   (le miroir doit etre mis a jour avant)"}
if __name__ == "__main__":
    a = sys.argv[1:]; jours = int(a[a.index("--jours") + 1]) if "--jours" in a else int(os.environ.get("VERITAS_CORPUS_JOURS", "60"))
    p = perimes(jours)
    if "--json" in a: print(json.dumps([dict(zip(("id", "juridiction", "source", "lu_le", "age_jours"), x)) for x in p], ensure_ascii=False))
    else:
        for i, j, s, lu, age in p: print(f"{i:28} {j:18} {'jamais lu' if lu is None else f'lu le {lu} ({age} j)'}   -> {CONSEIL.get(s, 'python3 -I corpus/fetch.py ' + i)}")
        print(f"{len(p)} texte(s) a relire (seuil {jours} jours)" if p else f"ok : tous les textes ont ete lus il y a moins de {jours} jours")
    sys.exit(1 if p else 0)
