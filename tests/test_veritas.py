"""Tests hors ligne de Veritas : registre, regles des cles, precedents par projet. Lancer : python3 -m unittest discover tests"""
import json, os, sys, tempfile, threading, unittest, urllib.request, urllib.error
ICI = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.mkdtemp()
os.environ["VERITAS_DB"] = os.path.join(TMP, "v.db"); os.environ["HOME"] = TMP
os.makedirs(os.path.join(TMP, ".config", "veritas"))
open(os.path.join(TMP, ".config", "veritas", "cles.env"), "w").write("VERITAS_CLE_ADMIN=cle-admin\nVERITAS_CLE_AGENTS=cle-agents\n")
sys.path.insert(0, os.path.join(ICI, "..", "service"))
import registre as R, serveur as S
from http.server import ThreadingHTTPServer

class Registre(unittest.TestCase):
    def setUp(self): self.c = R.connect(); self.addCleanup(self.c.close)
    def test_historique_en_ajout_seul(self):
        d = R.creer(self.c, {"projet": "p", "titre": "t"})
        for sql in ("DELETE FROM historique", "UPDATE historique SET acteur='x'"):
            with self.assertRaises(Exception): self.c.execute(sql)
            self.c.rollback()
    def test_valider_remplacer_chaine(self):
        d = R.creer(self.c, {"projet": "p", "titre": "t", "decision": "adopter"})
        self.assertEqual(d["statut"], "proposee")
        v = R.valider(self.c, d["id"], "Personne"); self.assertEqual(v["statut"], "decidee"); self.assertEqual(v["decideur"], "Personne")
        n = R.remplacer(self.c, d["id"], {"projet": "p", "titre": "t2"}, "x")
        self.assertEqual(R.chaine(self.c, n["id"]), [d["id"], n["id"]])
        self.assertEqual(R.get(self.c, d["id"])["statut"], "remplacee")
        self.assertEqual([h["action"] for h in R.historique(self.c, d["id"])], ["creation", "validation", "remplacement"])
    def test_statut_et_risque_invalides(self):
        with self.assertRaises(ValueError): R.creer(self.c, {"projet": "p", "titre": "t", "statut": "valide"})
        with self.assertRaises(ValueError): R.creer(self.c, {"projet": "p", "titre": "t", "risque": "enorme"})
    def test_precedents_limites_au_projet(self):
        R.creer(self.c, {"projet": "alpha", "titre": "consentement courriel prospection", "question": "consentement courriel prospection", "decision": "modifier"})
        self.assertEqual(len(R.precedents(self.c, "consentement courriel prospection", projet="alpha")), 1)
        self.assertEqual(R.precedents(self.c, "consentement courriel prospection", projet="beta"), [])
    def test_modification_sans_changement_ne_cree_pas_de_version(self):
        d = R.creer(self.c, {"projet": "p", "titre": "t", "risque": "moyen"})
        self.assertEqual(R.modifier(self.c, d["id"], {"risque": "moyen"}, "x")["version"], d["version"])
        self.assertEqual(R.modifier(self.c, d["id"], {"risque": "eleve"}, "x")["version"], d["version"] + 1)

class Serveur(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), S.H); cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def appel(self, m, p, corps=None, cle=None):
        r = urllib.request.Request(f"http://127.0.0.1:{self.port}/veritas{p}", method=m, data=json.dumps(corps).encode() if corps is not None else None,
                                   headers={"X-Veritas-Cle": cle or "", "Content-Type": "application/json"})
        try: x = urllib.request.urlopen(r); return x.status, json.load(x)
        except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
    def test_ecriture_sans_cle_refusee(self):
        self.assertEqual(self.appel("POST", "/api/decisions", {"projet": "p", "titre": "t"})[0], 401)
    def test_un_agent_propose_mais_ne_tranche_pas(self):
        c, d = self.appel("POST", "/api/decisions", {"projet": "p", "titre": "t"}, "cle-agents"); self.assertEqual(c, 201)
        self.assertEqual(self.appel("POST", f"/api/decisions/{d['id']}/valider", {"decideur": "agent"}, "cle-agents")[0], 403)
        self.assertEqual(self.appel("PATCH", f"/api/decisions/{d['id']}", {"statut": "decidee"}, "cle-agents")[0], 403)
        self.assertEqual(self.appel("POST", "/api/decisions", {"projet": "p", "titre": "u", "statut": "appliquee"}, "cle-agents")[0], 403)
    def test_le_proprietaire_valide_avec_un_nom(self):
        _, d = self.appel("POST", "/api/decisions", {"projet": "p", "titre": "t"}, "cle-admin")
        self.assertEqual(self.appel("POST", f"/api/decisions/{d['id']}/valider", {}, "cle-admin")[0], 400)
        c, v = self.appel("POST", f"/api/decisions/{d['id']}/valider", {"decideur": "Nom"}, "cle-admin"); self.assertEqual((c, v["statut"]), (200, "decidee"))
    def test_lecture_et_page(self):
        self.assertEqual(self.appel("GET", "/sante")[0], 200)
        self.assertEqual(self.appel("GET", "/api/decisions/INCONNUE")[0], 404)
if __name__ == "__main__": unittest.main()
