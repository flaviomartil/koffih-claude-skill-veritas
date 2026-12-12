"""Outils communs du corpus : nettoyage HTML et XML, requete HTTP avec reprises, decoupage en fenetres citables, index FTS5,
lecture du catalogue (catalogue.tsv et catalogue.d/*.tsv). Aucune source ici : elles vivent dans corpus/sources/."""
import csv, glob, html, time, os, re, subprocess, sys, sqlite3, datetime, urllib.request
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
        m=re.search(r"(?m)^Article ([LRDA]?\d[\w.-]*)\s*$",w) or re.search(r"(?m)^\s*(?:Article|Art\.|Section|art\.|§)?\s*(\d+(?:\.\d+)*(?:\s?[a-z])?)\s\.?\s",w)  # 1er : en-tete "Article L34-5" des textes LEGI ; 2e : ancien format
        c.execute("INSERT INTO chunks(code,juridiction,titre,ref,url,texte) VALUES(?,?,?,?,?,?)",(r["id"],r["juridiction"],r["titre"],m.group(1) if m else "",url,w))

COLONNES = ["id", "juridiction", "titre", "source", "ref", "langue"]
def catalogue():
    """Lignes de catalogue.tsv puis de catalogue.d/*.tsv (un fichier par contributeur : pas de conflit de fusion)."""
    out = []
    for f in [os.path.join(ICI, "catalogue.tsv")] + sorted(glob.glob(os.path.join(ICI, "catalogue.d", "*.tsv"))):
        out += [dict(r, _fichier=os.path.relpath(f, ICI)) for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t")]
    return out
