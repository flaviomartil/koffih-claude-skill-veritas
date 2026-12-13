"""Regle de coherence des avis : une divergence avec un precedent doit etre declaree, sinon on reprend le verdict du precedent."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "service"))
import avis
P = [{"id": "VER-2026-0006", "verdict": "modifier"}]
class Coherence(unittest.TestCase):
    def test_meme_verdict(self): self.assertEqual(avis.coherence("modifier", "j", "aucune", P), ("modifier", "j", ""))
    def test_sans_precedent(self): self.assertEqual(avis.coherence("adopter", "j", "aucune", [])[0], "adopter")
    def test_divergence_non_declaree_reprend_le_precedent(self):
        v, j, n = avis.coherence("adopter", "j", "aucune", P); self.assertEqual(v, "modifier"); self.assertIn("VER-2026-0006", n); self.assertTrue(j.endswith("j"))
    def test_divergence_declaree_est_gardee_et_ecrite(self):
        v, j, n = avis.coherence("adopter", "j", "VER-2026-0006 : la CNIL admet le B2B", P)
        self.assertEqual(v, "adopter"); self.assertTrue(j.startswith("Diverge de VER-2026-0006")); self.assertTrue(n)
if __name__ == "__main__": unittest.main()
