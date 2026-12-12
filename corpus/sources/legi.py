"""France : les codes et lois viennent de l'archive LEGI (DILA), extraite en un seul passage par corpus/legi.py,
pas texte par texte. Cette entree existe pour que le catalogue reste valide ; fetch.py renvoie vers legi.py."""
NOM = "legi"
REPERE = r"(?m)^Article ([LRDA]?\d[\w.-]*)\s*$"        # en-tete ecrit par corpus/legi.py : "Article L34-5"
def lire(r): raise ValueError("source legi : lancer `python3 -I corpus/legi.py` (une archive pour tous les textes)")
