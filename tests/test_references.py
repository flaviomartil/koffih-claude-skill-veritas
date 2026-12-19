"""Repérage des numéros d'article, une source après l'autre : un échantillon réel de chaque format, hors ligne."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "corpus"))
import commun, sources

def refs(nom, t):
    m = sources.MODULES[nom]; return [r for _, r in commun.articles(t, m.REPERE, getattr(m, "NORMALISER", None))]
def fen(nom, t):
    """(ref, texte) des fenetres de `t` comme l'indexeur les etiquette."""
    import sqlite3; c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE chunks(code,juridiction,titre,ref,url,texte)")
    commun.indexer(c, {"id": "x", "juridiction": "j", "titre": "t", "source": nom}, t, "u")
    return c.execute("SELECT ref,texte FROM chunks").fetchall()

class Sources(unittest.TestCase):
    def test_legi(self): self.assertEqual(refs("legi", "Article L34-5\nEst interdite\nArticle R10\nx\nArticle 54-5\ny\nArticle D98-1\nz"), ["L34-5", "R10", "54-5", "D98-1"])
    def test_eurlex(self): self.assertEqual(refs("eurlex", "Article premier\nObjet\nArticle 2\nx\nArticle 6\nLicéité\n1. Le traitement\nArticle 12bis\nx"), ["1", "2", "6"])
    def test_quebec(self): self.assertEqual(refs("lq", "1. La présente loi\n2. Est un renseignement\n3.1. Toute personne\n2021, c. 25, a. 103\n1° premier cas"), ["1", "2", "3.1"])
    def test_canada(self): self.assertEqual(refs("jc", " Certificat\n 4.01\n La présente partie\n 4.1\n (1)\n Dans le cas"), ["4.01", "4.1"])
    def test_royaume_uni(self): self.assertEqual(refs("uk", " Overview\n 1 1 This Act makes\n 2 Most processing\n Protection of personal data\n 2 1 The UK GDPR\n 2 The Commission\n Terms\n 3 1 This section"), ["1", "2", "3"])
    def test_australie(self): self.assertEqual(refs("au", "1 Short title\n This Act may be cited\n2 Commencement\n (1) Each provision\n12 December 2003\n2. Sections 3 to 14\n16 Unsolicited commercial electronic messages must not be sent\n (1) A person must not send"), ["1", "2", "16"])
    def test_nettoyage_menu_quebec(self):
        t = " Accueil\n Lois\nP-39.1 - Loi sur le prive\n Table des matieres\nA-2.1, r. 3.1\nReglement\n1. La presente loi\n2. Est un renseignement\n Afficher les sélections\nCyberlex"
        n = sources.MODULES["lq"].NETTOYER(t)
        self.assertTrue(n.startswith("P-39.1 - Loi sur le prive\n1. La presente loi")); self.assertNotIn("Cyberlex", n); self.assertNotIn("Table des matieres", n)

class Fenetres(unittest.TestCase):
    def test_fenetre_a_cheval_liste_les_deux_articles(self):
        t = "Article L1\n" + "a" * 1000 + "\n" + "a" * 1000 + "\nArticle L2\nb\n"
        self.assertEqual([r for r, _ in fen("legi", t)], ["L1", "L1, L2"])
    def test_une_fenetre_sans_en_tete_garde_l_article_en_cours(self):
        t = "Article L1\n" + "a" * 1000 + "\n" + "a" * 1000 + "\n" + "a" * 1000 + "\nArticle L2\nb\n"
        self.assertEqual([r for r, _ in fen("legi", t)], ["L1", "L1", "L1, L2"])
    def test_source_sans_motif_ne_plante_pas(self): self.assertEqual(fen("html", "texte sans articles\n" * 5)[0][0], "")
if __name__ == "__main__": unittest.main()
