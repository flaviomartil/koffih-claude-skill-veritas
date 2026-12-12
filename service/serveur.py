"""Veritas : serveur HTTP (127.0.0.1:8471, expose sur le private network par `tailscale serve --set-path /veritas`)."""
import json, os, sys, csv, io, re, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
sys.path.insert(0, os.path.dirname(__file__))
import registre as R, avis as A, corpus as K

PREFIX = "/veritas"
CLES = {}
for l in open(os.path.expanduser("~/.config/veritas/cles.env")):
    if "=" in l and not l.startswith("#"): k, v = l.strip().split("=", 1); CLES[k] = v
ACTEURS = {v: k.replace("VERITAS_CLE_", "").lower() for k, v in CLES.items()}
PAGE = open(os.path.join(os.path.dirname(__file__), "page.html"), encoding="utf-8").read()

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype="application/json; charset=utf-8", extra=None):
        b = body if isinstance(body, bytes) else (json.dumps(body, ensure_ascii=False) if not isinstance(body, str) else body).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store"); self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)
    def _acteur(self):
        return ACTEURS.get(self.headers.get("X-Veritas-Cle", ""))
    def _corps(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}") if n else {}
    def _route(self, m):
        u = urllib.parse.urlparse(self.path); p = u.path
        if p.startswith(PREFIX): p = p[len(PREFIX):] or "/"
        qs = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        c = R.connect()
        try:
            if m == "GET" and p in ("/", "/index.html"):
                return self._send(200, PAGE, "text/html; charset=utf-8", {"Content-Security-Policy": "default-src 'self' 'unsafe-inline'"})
            if m == "GET" and p == "/sante": return self._send(200, {"ok": True, "decisions": R.stats(c)["total"]})
            if m == "GET" and p == "/api/stats": return self._send(200, R.stats(c))
            if m == "GET" and p == "/api/decisions":
                return self._send(200, R.liste(c, qs.get("q", ""), qs.get("projet", ""), qs.get("statut", ""), qs.get("risque", ""),
                                               qs.get("juridiction", ""), qs.get("domaine", ""), qs.get("avocat", "")))
            if m == "GET" and p == "/api/echeances": return self._send(200, R.echeances(c, int(qs.get("jours", 0))))
            if m == "GET" and p == "/api/precedents": return self._send(200, R.precedents(c, qs.get("q", ""), projet=qs.get("projet", "")))
            if m == "GET" and p == "/api/export.csv":
                o = io.StringIO(); w = csv.writer(o); w.writerow(["id", "projet", "titre", "statut", "risque", "confiance", "juridiction", "domaine", "decision", "justification", "avocat_requis", "decideur", "decide_le", "revue_le", "maj_le"])
                for d in R.liste(c, limite=100000): w.writerow([d[k] for k in ("id", "projet", "titre", "statut", "risque", "confiance", "juridiction", "domaine", "decision", "justification", "avocat_requis", "decideur", "decide_le", "revue_le", "maj_le")])
                return self._send(200, o.getvalue().encode("utf-8-sig"), "text/csv; charset=utf-8", {"Content-Disposition": "attachment; filename=registre-veritas.csv"})
            mm = re.fullmatch(r"/api/decisions/([A-Za-z0-9_-]+)(?:/(historique|chaine|version/(\d+)))?", p)
            if m == "GET" and mm:
                d = R.get(c, mm.group(1))
                if not d: return self._send(404, {"erreur": "inconnue"})
                if mm.group(2) == "historique": return self._send(200, R.historique(c, d["id"]))
                if mm.group(2) == "chaine": return self._send(200, R.chaine(c, d["id"]))
                if mm.group(3): return self._send(200, R.instantane(c, d["id"], int(mm.group(3))))
                d["historique"] = R.historique(c, d["id"]); d["chaine"] = R.chaine(c, d["id"]); return self._send(200, d)
            if m == "GET" and p == "/api/corpus": return self._send(200, K.couverture())
            if m == "GET" and p == "/api/corpus/chercher": return self._send(200, K.chercher(qs.get("q", ""), [x for x in qs.get("juridiction", "").split(",") if x] or None))
            # ecritures : cle obligatoire
            if m in ("POST", "PATCH"):
                a = self._acteur()
                if not a: return self._send(401, {"erreur": "cle X-Veritas-Cle requise"})
                body = self._corps()
                restreint = a == "agents"   # un agent propose, il ne tranche jamais
                if restreint and (re.search(r"/(valider|remplacer)$", p) or (m == "PATCH" and body.get("statut") in ("decidee", "appliquee"))
                                  or (m == "POST" and p == "/api/decisions" and body.get("statut") in ("decidee", "appliquee"))):
                    return self._send(403, {"erreur": "une cle d'agent propose seulement : un humain valide"})
                if m == "POST" and p == "/api/decisions": return self._send(201, R.creer(c, body, body.get("auteur") or a))
                if mm and m == "PATCH" and not mm.group(2): return self._send(200, R.modifier(c, mm.group(1), body, body.pop("acteur", a)))
                mv = re.fullmatch(r"/api/decisions/([A-Za-z0-9_-]+)/(valider|remplacer|sources)", p)
                if mv and m == "POST":
                    if mv.group(2) == "valider":
                        if not body.get("decideur"): return self._send(400, {"erreur": "decideur obligatoire : un humain tranche"})
                        return self._send(200, R.valider(c, mv.group(1), body["decideur"], body.get("decision"), body.get("revue_le", ""), a))
                    if mv.group(2) == "remplacer": return self._send(201, R.remplacer(c, mv.group(1), body, a))
                    if mv.group(2) == "sources": return self._send(200, R.modifier(c, mv.group(1), {"sources": body.get("sources", [])}, a, "sources"))
                if m == "POST" and p == "/api/avis":
                    if not body.get("question") or not body.get("projet"): return self._send(400, {"erreur": "question et projet obligatoires"})
                    try: return self._send(200, A.avis(body["question"], body["projet"], body.get("juridiction", ""), body.get("contexte", ""), body.get("domaine", ""), body.get("demandeur") or a, bool(body.get("a_blanc"))))
                    except RuntimeError as e: return self._send(503, {"erreur": str(e)})
                if m == "POST" and p == "/api/verifier-sources": return self._send(200, R.verifier_sources(c, body.get("ids")))
            return self._send(404, {"erreur": "route inconnue"})
        except (ValueError, KeyError, json.JSONDecodeError) as e: return self._send(400, {"erreur": str(e)})
        finally: c.close()
    def do_GET(self): self._route("GET")
    def do_POST(self): self._route("POST")
    def do_PATCH(self): self._route("PATCH")

if __name__ == "__main__":
    R.connect().close()
    ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("VERITAS_PORT", 8471))), H).serve_forever()
