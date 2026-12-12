PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS decisions(
 id TEXT PRIMARY KEY, projet TEXT NOT NULL, titre TEXT NOT NULL, question TEXT NOT NULL DEFAULT '',
 contexte TEXT DEFAULT '', juridiction TEXT DEFAULT '', domaine TEXT DEFAULT '',
 statut TEXT NOT NULL DEFAULT 'proposee'
   CHECK(statut IN('proposee','decidee','appliquee','a_reviser','revoquee','remplacee')),
 decision TEXT NOT NULL DEFAULT '', verdict TEXT DEFAULT '', options TEXT DEFAULT '[]',
 justification TEXT DEFAULT '', risque TEXT DEFAULT 'moyen' CHECK(risque IN('faible','moyen','eleve','critique')),
 confiance TEXT DEFAULT 'moyenne' CHECK(confiance IN('faible','moyenne','haute')),
 avocat_requis INTEGER DEFAULT 0, avocat_motif TEXT DEFAULT '',
 auteur TEXT DEFAULT 'veritas', decideur TEXT DEFAULT '', decide_le TEXT DEFAULT '',
 revue_le TEXT DEFAULT '', declencheur_revision TEXT DEFAULT '',
 remplace TEXT DEFAULT '', remplace_par TEXT DEFAULT '', depend_de TEXT DEFAULT '[]',
 tags TEXT DEFAULT '[]', actions TEXT DEFAULT '[]', origine TEXT DEFAULT '', cout_usd REAL DEFAULT 0,
 cree_le TEXT NOT NULL, maj_le TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS sources(
 id INTEGER PRIMARY KEY AUTOINCREMENT, decision_id TEXT NOT NULL REFERENCES decisions(id),
 citation TEXT DEFAULT '', url TEXT DEFAULT '', lu_le TEXT DEFAULT '', empreinte TEXT DEFAULT '',
 niveau TEXT DEFAULT 'non_verifie' CHECK(niveau IN('primaire','secondaire','recherche_ia','non_verifie')),
 verifie_le TEXT DEFAULT '', etat TEXT DEFAULT 'a_verifier' CHECK(etat IN('a_verifier','ok','change','injoignable')));
CREATE TABLE IF NOT EXISTS historique(
 id INTEGER PRIMARY KEY AUTOINCREMENT, decision_id TEXT NOT NULL, version INTEGER NOT NULL,
 date TEXT NOT NULL, acteur TEXT NOT NULL, action TEXT NOT NULL, champs TEXT DEFAULT '[]', instantane TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS historique_pas_de_maj BEFORE UPDATE ON historique BEGIN SELECT RAISE(ABORT,'historique en ajout seul'); END;
CREATE TRIGGER IF NOT EXISTS historique_pas_de_suppr BEFORE DELETE ON historique BEGIN SELECT RAISE(ABORT,'historique en ajout seul'); END;
CREATE TABLE IF NOT EXISTS consultations(
 id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT NOT NULL, projet TEXT, demandeur TEXT, question TEXT,
 decisions_citees TEXT DEFAULT '[]', cout_usd REAL DEFAULT 0, reponse TEXT DEFAULT '');
CREATE VIRTUAL TABLE IF NOT EXISTS decisions_fts USING fts5(id UNINDEXED,titre,question,decision,justification,tags,projet,tokenize='unicode61 remove_diacritics 2');
