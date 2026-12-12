"""Tests hors ligne du corpus : le catalogue est valide, les sources sont decouvertes, une mauvaise contribution est refusee."""
import os, sys, unittest
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "corpus"))
import commun, sources, verifier_catalogue as V

def ligne(**k):
    r = {"id": "us-ccpa", "juridiction": "Etats-Unis", "titre": "CCPA", "source": "html", "ref": "https://leginfo.legislature.ca.gov/x", "langue": "en", "_fichier": "catalogue.d/us.tsv", "licence": "domaine public"}
    r.update(k); return r

class Catalogue(unittest.TestCase):
    def test_catalogue_du_depot_est_valide(self): self.assertEqual(V.verifier(), [])
    def test_sources_decouvertes(self): self.assertTrue({"jc", "lq", "eurlex", "uk", "legi", "html", "xml"} <= set(sources.REGISTRE))
    def test_contribution_correcte(self): self.assertEqual(V.verifier([ligne()]), [])
    def test_refus(self):
        cas = {"id en double": [ligne(), ligne()], "source inconnue": [ligne(source="magie")], "id invalide": [ligne(id="CCPA")],
               "https": [ligne(ref="http://x")], "licence": [ligne(licence="")], "langue": [ligne(langue="english")], "colonne vide": [ligne(titre="")]}
        for nom, l in cas.items():
            with self.subTest(nom): self.assertTrue(any(nom.split()[0] in p for p in V.verifier(l)), V.verifier(l))
    def test_source_generique_html(self):
        commun_get = sources.page_html.get; sources.page_html.get = lambda u, **k: "<html><body><p>Article 1</p><p>Texte.</p></body></html>"
        try: t, u = sources.lire(ligne()); self.assertIn("Article 1", t); self.assertEqual(u, ligne()["ref"])
        finally: sources.page_html.get = commun_get
    def test_source_inconnue_levee(self):
        with self.assertRaises(ValueError): sources.lire(ligne(source="magie"))
if __name__ == "__main__": unittest.main()
