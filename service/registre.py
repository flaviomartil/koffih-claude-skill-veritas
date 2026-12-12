"""Registre des decisions de Veritas : SQLite, historique en ajout seul, recherche plein texte."""
import json, os, re, sqlite3, datetime, hashlib

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB = os.environ.get("VERITAS_DB", os.path.join(RACINE, "data", "veritas.db"))
STATUTS = ("proposee", "decidee", "appliquee", "a_reviser", "revoquee", "remplacee")
RISQUES = ("faible", "moyen", "eleve", "critique")
JSONS = ("options", "depend_de", "tags", "actions")
CHAMPS = ("projet titre question contexte juridiction domaine statut decision verdict options justification risque "
          "confiance avocat_requis avocat_motif auteur decideur decide_le revue_le declencheur_revision remplace "
          "remplace_par depend_de tags actions origine cout_usd").split()

def now(): return datetime.datetime.now().astimezone().isoformat(timespec="seconds")

def connect():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB, timeout=30); c.row_factory = sqlite3.Row
    c.executescript(open(os.path.join(os.path.dirname(__file__), "schema.sql")).read())
    return c

def _row(r, c=None):
    d = dict(r)
    for k in JSONS: d[k] = json.loads(d.get(k) or "[]")
    d["avocat_requis"] = bool(d["avocat_requis"])
    return d

def _fts(c, d):
    c.execute("DELETE FROM decisions_fts WHERE id=?", (d["id"],))
    c.execute("INSERT INTO decisions_fts VALUES(?,?,?,?,?,?,?)", (d["id"], d["titre"], d["question"], d["decision"],
              d["justification"], " ".join(d["tags"]) if isinstance(d["tags"], list) else d["tags"], d["projet"]))

def _snapshot(c, id, acteur, action, champs):
    d = get(c, id); v = d["version"]
    c.execute("INSERT INTO historique(decision_id,version,date,acteur,action,champs,instantane) VALUES(?,?,?,?,?,?,?)",
              (id, v, now(), acteur, action, json.dumps(champs), json.dumps(d, ensure_ascii=False)))

def nouvel_id(c):
    an = datetime.date.today().year
    n = c.execute("SELECT COUNT(*) FROM decisions WHERE id LIKE ?", (f"VER-{an}-%",)).fetchone()[0] + 1
    while c.execute("SELECT 1 FROM decisions WHERE id=?", (f"VER-{an}-{n:04d}",)).fetchone(): n += 1
    return f"VER-{an}-{n:04d}"

def _norm(p):
    out = {}
    for k in CHAMPS:
        if k in p:
            v = p[k]
            if k in JSONS: v = json.dumps(v if isinstance(v, (list, dict)) else json.loads(v or "[]"), ensure_ascii=False)
            if k == "avocat_requis": v = 1 if v else 0
            out[k] = v
    if out.get("statut", "proposee") not in STATUTS: raise ValueError("statut invalide")
    if out.get("risque", "moyen") not in RISQUES: raise ValueError("risque invalide")
    return out

def creer(c, p, acteur="veritas"):
    if not p.get("projet") or not p.get("titre"): raise ValueError("projet et titre obligatoires")
    v = _norm(p); id = p.get("id") or nouvel_id(c); t = now()
    cols = ["id", "cree_le", "maj_le"] + list(v); vals = [id, t, t] + list(v.values())
    c.execute(f"INSERT INTO decisions({','.join(cols)}) VALUES({','.join('?'*len(cols))})", vals)
    for s in p.get("sources", []): ajouter_source(c, id, s)
    _snapshot(c, id, acteur, "creation", list(v)); _fts(c, get(c, id)); c.commit(); return get(c, id)

def get(c, id):
    r = c.execute("SELECT * FROM decisions WHERE id=?", (id,)).fetchone()
    if not r: return None
    d = _row(r)
    d["sources"] = [dict(s) for s in c.execute("SELECT * FROM sources WHERE decision_id=? ORDER BY id", (id,))]
    d["remplacee_par_chaine"] = d["remplace_par"]
    return d

def ajouter_source(c, id, s):
    c.execute("INSERT INTO sources(decision_id,citation,url,lu_le,empreinte,niveau,verifie_le,etat) VALUES(?,?,?,?,?,?,?,?)",
              (id, s.get("citation", ""), s.get("url", ""), s.get("lu_le", ""), s.get("empreinte", ""),
               s.get("niveau", "non_verifie"), s.get("verifie_le", ""), s.get("etat", "a_verifier")))

def modifier(c, id, patch, acteur, action="modification"):
    d = get(c, id)
    if not d: raise KeyError(id)
    v = _norm(patch); chg = {k: x for k, x in v.items() if json.dumps(d[k], ensure_ascii=False) != (x if k not in JSONS else x) and
                              (k not in JSONS or d[k] != json.loads(x)) and (k == "avocat_requis" and bool(x) != d[k] or k != "avocat_requis" and (k in JSONS or d[k] != x))}
    if not chg and "sources" not in patch: return d
    sets = ",".join(f"{k}=?" for k in chg) + (",", "")[not chg] + "maj_le=?,version=version+1"
    c.execute(f"UPDATE decisions SET {sets} WHERE id=?", list(chg.values()) + [now(), id])
    for s in patch.get("sources", []): ajouter_source(c, id, s)
    _snapshot(c, id, acteur, action, list(chg) + (["sources"] if patch.get("sources") else []))
    _fts(c, get(c, id)); c.commit(); return get(c, id)

def valider(c, id, decideur, decision=None, revue_le="", acteur=None):
    """Le decideur humain tranche : la decision passe a `decidee`. Rien n'est `appliquee` sans ce geste."""
    p = {"statut": "decidee", "decideur": decideur, "decide_le": now()}
    if decision: p["decision"] = decision
    if revue_le: p["revue_le"] = revue_le
    return modifier(c, id, p, acteur or decideur, "validation")

def remplacer(c, ancien, nouveau_payload, acteur):
    n = creer(c, {**nouveau_payload, "remplace": ancien}, acteur)
    modifier(c, ancien, {"statut": "remplacee", "remplace_par": n["id"]}, acteur, "remplacement")
    return n

def chaine(c, id):
    """Remonte puis descend la chaine de remplacement."""
    d = get(c, id); out = []
    cur = d
    while cur and cur["remplace"]: cur = get(c, cur["remplace"]); cur and out.insert(0, cur["id"])
    out.append(id); cur = d
    while cur and cur["remplace_par"]: cur = get(c, cur["remplace_par"]); cur and out.append(cur["id"])
    return out

def liste(c, q="", projet="", statut="", risque="", juridiction="", domaine="", avocat="", limite=500):
    where, args = [], []
    if q:
        m = " ".join(t + "*" for t in re.findall(r"\w+", q))
        where.append("id IN (SELECT id FROM decisions_fts WHERE decisions_fts MATCH ?)"); args.append(m or q)
    for col, val in (("projet", projet), ("statut", statut), ("risque", risque), ("juridiction", juridiction), ("domaine", domaine)):
        if val: where.append(f"{col}=?"); args.append(val)
    if avocat in ("1", "0"): where.append("avocat_requis=?"); args.append(int(avocat))
    sql = "SELECT * FROM decisions" + (" WHERE " + " AND ".join(where) if where else "")
    sql += " ORDER BY CASE risque WHEN 'critique' THEN 0 WHEN 'eleve' THEN 1 WHEN 'moyen' THEN 2 ELSE 3 END, maj_le DESC LIMIT ?"
    return [_row(r) for r in c.execute(sql, args + [limite])]

def historique(c, id):
    return [dict(r, champs=json.loads(r["champs"])) for r in c.execute(
        "SELECT id,version,date,acteur,action,champs FROM historique WHERE decision_id=? ORDER BY id", (id,))]

def instantane(c, id, version):
    r = c.execute("SELECT instantane FROM historique WHERE decision_id=? AND version=? ORDER BY id DESC", (id, version)).fetchone()
    return json.loads(r[0]) if r else None

def echeances(c, jours=0):
    lim = (datetime.date.today() + datetime.timedelta(days=jours)).isoformat()
    return [_row(r) for r in c.execute(
        "SELECT * FROM decisions WHERE revue_le!='' AND substr(revue_le,1,10)<=? AND statut IN('decidee','appliquee') ORDER BY revue_le", (lim,))]

def precedents(c, q, limite=8, projet=""):
    """Decisions deja prises proches d'une question : sert a rester coherent, et a ne pas se contredire en silence."""
    m = " OR ".join(t + "*" for t in re.findall(r"\w{4,}", q)[:12])
    if not m: return []
    ids = [r[0] for r in c.execute("SELECT id FROM decisions_fts WHERE decisions_fts MATCH ? ORDER BY rank LIMIT ?", (m, limite))]
    out = [get(c, i) for i in ids]
    return [d for d in out if d["statut"] not in ("revoquee", "remplacee") and (not projet or d["projet"] in (projet, "flotte"))]

def stats(c):
    def g(col): return {r[0] or "": r[1] for r in c.execute(f"SELECT {col},COUNT(*) FROM decisions GROUP BY {col}")}
    return {"total": c.execute("SELECT COUNT(*) FROM decisions").fetchone()[0], "statut": g("statut"), "risque": g("risque"),
            "projet": g("projet"), "juridiction": g("juridiction"), "domaine": g("domaine"),
            "avocat_requis": c.execute("SELECT COUNT(*) FROM decisions WHERE avocat_requis=1 AND statut NOT IN('revoquee','remplacee')").fetchone()[0],
            "sans_validation": c.execute("SELECT COUNT(*) FROM decisions WHERE statut='proposee'").fetchone()[0],
            "revues_dues": len(echeances(c)),
            "cout_usd": round(c.execute("SELECT COALESCE(SUM(cout_usd),0) FROM decisions").fetchone()[0], 4)}

def verifier_sources(c, ids=None, delai=20):
    """Relit chaque URL de source : `change` si l'empreinte du texte differe (la decision passe a `a_reviser`), `injoignable` si la page ne repond pas ou la bloque (informatif seulement)."""
    import urllib.request
    n = {"ok": 0, "change": 0, "injoignable": 0}
    for s in c.execute("SELECT * FROM sources WHERE url LIKE 'http%'").fetchall():
        if ids and s["decision_id"] not in ids: continue
        try:
            rq = urllib.request.Request(s["url"], headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/130"})
            t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", urllib.request.urlopen(rq, timeout=delai).read().decode("utf-8", "ignore")))
            h = hashlib.sha256(t.encode()).hexdigest()[:16]
            etat = "ok" if (not s["empreinte"] or s["empreinte"] == h) else "change"
        except Exception: etat, h = "injoignable", s["empreinte"]
        c.execute("UPDATE sources SET etat=?,empreinte=?,verifie_le=? WHERE id=?", (etat, h if etat != "change" else s["empreinte"], now(), s["id"])); n[etat] += 1
        if etat == "change":   # une page injoignable ou bloquee (403) ne prouve rien : seule une page changee remet en cause
            d = get(c, s["decision_id"])
            if d["statut"] in ("decidee", "appliquee"):
                modifier(c, d["id"], {"statut": "a_reviser"}, "veritas", f"source_{etat}")
    c.commit(); return n
