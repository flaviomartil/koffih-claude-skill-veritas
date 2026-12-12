"""Telecharge et normalise le corpus de Veritas : texte brut par texte de loi, fenetres citables, index FTS5.
Usage : fetch.py [id ...]   (sans argument : tout ce qui manque). Idempotent. Rien n'est invente : une source
injoignable est ecrite dans corpus/echecs.tsv, jamais comblee de memoire."""
import csv, html, os, re, subprocess, sys, sqlite3, datetime, urllib.request
from html.parser import HTMLParser
ICI = os.path.dirname(os.path.abspath(__file__)); TXT = os.path.join(ICI, "texte"); os.makedirs(TXT, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) Chrome/130"
class T(HTMLParser):
    BLOC = {"p","div","br","li","tr","h1","h2","h3","h4","h5","h6","section","article","table","dt","dd"}
    def __init__(s): super().__init__(); s.o=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in("script","style","nav","header","footer"): s.skip+=1
        if t in s.BLOC: s.o.append("\n")
    def handle_endtag(s,t):
        if t in("script","style","nav","header","footer"): s.skip=max(0,s.skip-1)
        if t in s.BLOC: s.o.append("\n")
    def handle_data(s,d):
        if not s.skip: s.o.append(d)
def texte(h):
    p=T(); p.feed(h); t=html.unescape("".join(p.o))
    t=re.sub(r"[ \t ]+"," ",t); t=re.sub(r"\n\s*\n+","\n",t); return t.strip()
def xml_texte(x):
    x=re.sub(r"</(Section|Subsection|Paragraph|Subparagraph|Definition|MarginalNote|Heading|Label|P1group|P1|P2|Text|Title)>","\n",x)
    return texte(re.sub(r"<[^>]+>"," ",x).replace(" \n","\n"))
import time
def get(url,binaire=False,entetes=None):
    """Trois essais espaces : LegisQuebec rend des 503 par intermittence."""
    for n in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":UA,"Accept-Language":"fr,en",**(entetes or {})}),timeout=120).read()
            if not r: raise OSError("reponse vide")
            return r if binaire else r.decode("utf-8","ignore")
        except Exception:
            if n==3: raise
            time.sleep(6*(n+1))
def source(r):
    s,ref=r["source"],r["ref"]
    if s=="jc":
        f=os.path.join(ICI,"brut","jc",ref)
        if not os.path.exists(f): subprocess.run(["git","-C",os.path.join(ICI,"brut","jc"),"sparse-checkout","add",ref],check=True,capture_output=True)
        return xml_texte(open(f,encoding="utf-8",errors="ignore").read()), f"https://laws-lois.justice.gc.ca/{ref.split('/',1)[0]}/{'lois' if ref.startswith('fra') else 'acts'}/{os.path.basename(ref)[:-4]}/"
    if s=="lq": time.sleep(3); u=f"https://www.legisquebec.gouv.qc.ca/fr/document/lc/{ref}"; return texte(get(u)),u
    if s=="eurlex":
        l={"fr":"fra","en":"eng"}[r["langue"]]; return texte(get(f"https://publications.europa.eu/resource/celex/{ref}",entetes={"Accept":"application/xhtml+xml, text/html;q=0.8","Accept-Language":l})),f"https://eur-lex.europa.eu/legal-content/{r['langue'].upper()}/TXT/?uri=CELEX:{ref}"
    if s=="uk": u=f"https://www.legislation.gov.uk/{ref}/data.xml"; return xml_texte(get(u)),f"https://www.legislation.gov.uk/{ref}"
    raise ValueError("source inconnue "+s)
def fenetres(t,taille=1800):
    out,cur=[],""
    for para in t.split("\n"):
        if len(cur)+len(para)>taille and cur: out.append(cur); cur=cur[-200:] if False else ""
        cur+=para+"\n"
    if cur.strip(): out.append(cur)
    return out
def indexer(c,r,t,url):
    c.execute("DELETE FROM chunks WHERE code=?",(r["id"],))
    for i,w in enumerate(fenetres(t)):
        m=re.search(r"(?m)^\s*(?:Article|Art\.|Section|art\.)?\s*(\d+(?:\.\d+)*(?:\s?[a-z])?)\s\.?\s",w)
        c.execute("INSERT INTO chunks(code,juridiction,titre,ref,url,texte) VALUES(?,?,?,?,?,?)",(r["id"],r["juridiction"],r["titre"],m.group(1) if m else "",url,w))
def main(ids):
    c=sqlite3.connect(os.path.join(ICI,"corpus.db"))
    c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS chunks USING fts5(code UNINDEXED,juridiction UNINDEXED,titre UNINDEXED,ref UNINDEXED,url UNINDEXED,texte,tokenize='unicode61 remove_diacritics 2')")
    c.execute("CREATE TABLE IF NOT EXISTS textes(id TEXT PRIMARY KEY,juridiction,titre,url,mots INTEGER,lu_le)")
    echecs=open(os.path.join(ICI,"echecs.tsv"),"a")
    for r in csv.DictReader(open(os.path.join(ICI,"catalogue.tsv"),encoding="utf-8"),delimiter="\t"):
        if ids and r["id"] not in ids: continue
        if not ids and c.execute("SELECT 1 FROM textes WHERE id=?",(r["id"],)).fetchone(): continue
        try:
            t,u=source(r)
            if len(t)<2000: raise ValueError(f"texte trop court ({len(t)} car.)")
            os.makedirs(os.path.join(TXT,r["juridiction"]),exist_ok=True); open(os.path.join(TXT,r["juridiction"],r["id"]+".txt"),"w").write(t)
            indexer(c,r,t,u); c.execute("INSERT OR REPLACE INTO textes VALUES(?,?,?,?,?,?)",(r["id"],r["juridiction"],r["titre"],u,len(t.split()),datetime.date.today().isoformat())); c.commit()
            print("ok",r["id"],len(t.split()),"mots")
        except Exception as e:
            print("ECHEC",r["id"],e); echecs.write(f"{datetime.date.today()}\t{r['id']}\t{e}\n"); echecs.flush()
if __name__=="__main__": main(sys.argv[1:])
