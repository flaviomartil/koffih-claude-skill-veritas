"""Alerte de peremption du corpus : un texte trop ancien est signale, un recent non, un texte jamais lu l'est aussi."""
import datetime, os, sqlite3, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpus"))
import commun, peremption
class Peremption(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "catalogue.d"))
        open(os.path.join(d, "catalogue.tsv"), "w").write("id\tjuridiction\ttitre\tsource\tref\tlangue\nfr-a\tFrance\tA\tlegi\tx\tfr\nfr-b\tFrance\tB\tlegi\ty\tfr\nfr-c\tFrance\tC\thtml\thttps://z\tfr\n")
        c = sqlite3.connect(os.path.join(d, "corpus.db")); c.execute("CREATE TABLE textes(id TEXT PRIMARY KEY,juridiction,titre,url,mots INTEGER,lu_le)")
        c.execute("INSERT INTO textes VALUES('fr-a','France','A','',1,'2026-01-01')"); c.execute("INSERT INTO textes VALUES('fr-b','France','B','',1,'2026-12-01')"); c.commit(); c.close()
        self.ancien = (commun.ICI, peremption.ICI); commun.ICI = d; peremption.ICI = d
    def tearDown(self): commun.ICI, peremption.ICI = self.ancien
    def test_ancien_recent_et_jamais_lu(self):
        p = peremption.perimes(60, datetime.date(2026, 12, 12)); ids = [x[0] for x in p]
        self.assertIn("fr-a", ids); self.assertNotIn("fr-b", ids); self.assertIn("fr-c", ids)
        self.assertEqual(next(x for x in p if x[0] == "fr-a")[4], 345)
    def test_seuil(self): self.assertNotIn("fr-a", [x[0] for x in peremption.perimes(400, datetime.date(2026, 12, 12))])
if __name__ == "__main__": unittest.main()
