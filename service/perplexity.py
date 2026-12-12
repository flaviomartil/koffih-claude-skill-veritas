"""Appel serie et plafonne a l'API Agent de Perplexity, avec bascule entre plusieurs cles.
Cles : fichiers listes dans VERITAS_PERPLEXITY_CLES (separes par des espaces), chacun contenant PERPLEXITY_API_KEY=...
(defaut : ~/.config/perplexity/cle2.env puis cle.env). Une cle n'est jamais journalisee ni passee en argument."""
import fcntl, json, os, re, datetime, urllib.request, urllib.error
ETAT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); os.makedirs(ETAT, exist_ok=True)
URL = os.environ.get("PERPLEXITY_URL", "https://api.perplexity.ai/v1/agent")
PLAFOND_JOUR = float(os.environ.get("VERITAS_PLAFOND_JOUR_USD", "6"))
FICHIERS = os.environ.get("VERITAS_PERPLEXITY_CLES", "~/.config/perplexity/cle2.env ~/.config/perplexity/cle.env").split()
def _cle(f):
    f = os.path.expanduser(f)
    if not os.path.isfile(f): return None
    for l in open(f):
        m = re.match(r"\s*(?:export\s+)?PERPLEXITY_API_KEY\s*=\s*['\"]?([^'\"\s]+)", l)
        if m: return m.group(1)
def depense_jour():
    f = os.path.join(ETAT, "depense.tsv"); t = 0.0; j = datetime.date.today().isoformat()
    if os.path.exists(f):
        for l in open(f):
            c = l.rstrip("\n").split("\t")
            if c[0].startswith(j):
                try: t += float(c[1])
                except (ValueError, IndexError): pass
    return t
def interroger(question, effort="high"):
    if depense_jour() >= PLAFOND_JOUR: raise RuntimeError(f"plafond du jour atteint ({PLAFOND_JOUR} USD)")
    corps = json.dumps({"effort": effort, "input": question}).encode()
    with open(os.path.join(ETAT, "verrou"), "w") as v:
        try: fcntl.flock(v, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: raise RuntimeError("un appel Perplexity est deja en cours (appels en serie)")
        d, dernier = None, "aucune cle lisible dans " + " ".join(FICHIERS)
        for f in FICHIERS:
            k = _cle(f)
            if not k: continue
            rq = urllib.request.Request(URL, data=corps, headers={"Authorization": "Bearer " + k, "Content-Type": "application/json"})
            try: d = json.load(urllib.request.urlopen(rq, timeout=600)); break
            except urllib.error.HTTPError as e:
                txt = e.read().decode("utf-8", "ignore")[:300]; dernier = f"HTTP {e.code} ({os.path.basename(f)}) {txt}"
                if e.code in (401, 402, 403) or (e.code == 429 and re.search(r"credit|quota|balance|billing", txt, re.I)): continue
                raise RuntimeError(dernier)
        if d is None: raise RuntimeError(dernier)
    if d.get("error"): raise RuntimeError(f"Perplexity : {d['error']}")
    txt, src = [], []
    for o in d.get("output", []):
        if o.get("type") == "message": txt += [c.get("text", "") for c in o.get("content", [])]
        if o.get("type") == "search_results": src += [{"titre": x.get("title"), "url": x.get("url"), "date": x.get("date")} for x in o.get("results", [])]
    cout = float((d.get("usage") or {}).get("cost", {}).get("total_cost") or 0)
    open(os.path.join(ETAT, "depense.tsv"), "a").write(f"{datetime.datetime.now().isoformat(timespec='seconds')}\t{cout}\n")
    if not txt: raise RuntimeError("reponse vide")
    return {"texte": "\n".join(txt), "sources": src, "cout_usd": cout}
