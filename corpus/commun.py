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
    return [w for _,w in fenetres_pos(t,taille)]
def fenetres_pos(t,taille=1800):
    """Fenetres citables avec leur position (en caracteres) dans le texte."""
    out,cur,debut,pos=[],"",0,0
    for para in t.split("\n"):
        if len(cur)+len(para)>taille and cur: out.append((debut,cur)); cur=""; debut=pos
        cur+=para+"\n"; pos+=len(para)+1
    if cur.strip(): out.append((debut,cur))
    return out
def articles(t,motif,norm=None):
    """Positions des en-tetes d'article : [(position, ref)]. `motif` a un groupe : le numero (la position est celle du groupe)."""
    out=[]
    for m in re.finditer(motif,t):
        ref=m.group(1).strip(); ref=norm(ref) if norm else ref
        out.append((m.start(1),ref))
    return out
def indexer(c,r,t,url):
    """Une fenetre porte les numeros des articles qu elle touche : celui qui la commence (repris de la fenetre precedente) et ceux qui y commencent."""
    import sources
    c.execute("DELETE FROM chunks WHERE code=?",(r["id"],))
    mod=sources.MODULES.get(r["source"]); motif=getattr(mod,"REPERE",None); norm=getattr(mod,"NORMALISER",None)
    reps=articles(t,motif,norm) if motif else []
    fen=fenetres_pos(t); k=0; courant=""
    for i,(deb,w) in enumerate(fen):
        fin=fen[i+1][0] if i+1<len(fen) else len(t)+1
        dans=[(p,ref) for p,ref in reps if deb<=p<fin]
        touches=([courant] if courant and (not dans or dans[0][0]-deb>40) else [])+[ref for _,ref in dans]
        touches=list(dict.fromkeys(touches))
        ref=", ".join(touches) if len(touches)<=3 else f"{touches[0]} a {touches[-1]}"   # tous les articles que la fenetre touche
        if dans: courant=dans[-1][1]
        c.execute("INSERT INTO chunks(code,juridiction,titre,ref,url,texte) VALUES(?,?,?,?,?,?)",(r["id"],r["juridiction"],r["titre"],ref,url,w))
COLONNES = ["id", "juridiction", "titre", "source", "ref", "langue"]
def catalogue():
    """Lignes de catalogue.tsv puis de catalogue.d/*.tsv (un fichier par contributeur : pas de conflit de fusion)."""
    out = []
    for f in [os.path.join(ICI, "catalogue.tsv")] + sorted(glob.glob(os.path.join(ICI, "catalogue.d", "*.tsv"))):
        out += [dict(r, _fichier=os.path.relpath(f, ICI)) for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t")]
    return out
