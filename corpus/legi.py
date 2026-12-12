"""Extrait de l'archive ouverte LEGI (DILA, sans cle) les codes et lois utiles, articles en vigueur seulement, et les indexe.
Usage : legi.py [archive.tar.gz]. Les identifiants LEGITEXT viennent du catalogue (colonne ref, source `legi`)."""
import csv, os, re, sys, tarfile, sqlite3, datetime, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch as F
ICI = F.ICI
arch = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "brut", "legi-global.tar.gz")
cat = {r["ref"]: r for r in csv.DictReader(open(os.path.join(ICI, "catalogue.tsv"), encoding="utf-8"), delimiter="\t") if r["source"] == "legi"}
art = {k: [] for k in cat}
def balise(x, n):
    m = re.search(r"<%s[^>]*>(.*?)</%s>" % (n, n), x, re.S); return m.group(1) if m else ""
with tarfile.open(arch, "r|gz") as t:
    for m in t:
        if not m.isfile() or "/article/" not in m.name or not m.name.endswith(".xml"): continue
        x = t.extractfile(m).read().decode("utf-8", "ignore")
        if "<ETAT>VIGUEUR" not in x: continue
        ids = [m for m in re.findall(r'<TITRE_TXT[^>]*\sid_txt="(LEGITEXT\d+)"', x) if m in cat]
        c0 = re.search(r'<TEXTE[^>]*\scid="(LEGITEXT\d+)"', x)
        if c0 and c0.group(1) in cat: ids.append(c0.group(1))
        if not ids: continue
        cid = ids[0]
        num = balise(x, "NUM").strip(); txt = F.texte(balise(x, "BLOC_TEXTUEL"))
        if txt: art[cid].append((num, txt))
c = sqlite3.connect(os.path.join(ICI, "corpus.db"))
SEUL = set(os.environ.get("SEUL", "").split(",")) - {""}
for k, r in cat.items():
    if SEUL and r["id"] not in SEUL: continue
    a = art[k]
    if not a: print("ECHEC", r["id"], "aucun article en vigueur"); open(os.path.join(ICI, "echecs.tsv"), "a").write(f"{datetime.date.today()}\t{r['id']}\taucun article\n"); continue
    def cle(n): return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", n)]
    a.sort(key=lambda z: cle(z[0])); texte = "\n".join(f"Article {n}\n{t}" for n, t in a)
    os.makedirs(os.path.join(F.TXT, r["juridiction"]), exist_ok=True); open(os.path.join(F.TXT, r["juridiction"], r["id"] + ".txt"), "w").write(texte)
    url = f"https://www.legifrance.gouv.fr/codes/texte_lc/{k}"
    F.indexer(c, r, texte, url)
    c.execute("INSERT OR REPLACE INTO textes VALUES(?,?,?,?,?,?)", (r["id"], r["juridiction"], r["titre"], url, len(texte.split()), datetime.date.today().isoformat())); c.commit()
    print("ok", r["id"], len(a), "articles")
