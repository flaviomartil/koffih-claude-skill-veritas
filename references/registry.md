# The decision register

Every legal decision lives in one register shared by all projects. Page: `<service>/veritas/`. API below. The
history of each decision is append-only (the database refuses updates and deletes on it).

## Fields
`id` (VER-YYYY-NNNN, or a project prefix when imported), `projet`, `titre`, `question`, `contexte`, `juridiction`,
`domaine`, `statut`, `decision`, `verdict` (adopter, modifier, refuser, avocat), `options` (rejected, with reasons),
`justification`, `risque` (faible, moyen, eleve, critique), `confiance` (faible, moyenne, haute), `avocat_requis`
and `avocat_motif`, `auteur` (veritas, perplexity, a person), `decideur` and `decide_le`, `revue_le`,
`declencheur_revision`, `remplace` and `remplace_par`, `depend_de`, `tags`, `actions` (checks to run after
implementation), `sources` (citation, url, read date, level, state), `cout_usd`, `version`.

## Statuses
`proposee` (written, nobody has decided) then `decidee` (a named person validated) then `appliquee` (implemented).
`a_reviser` (a source changed, or the review date passed). `revoquee` (withdrawn). `remplacee` (a newer decision
replaces it; the old one stays readable).

## Source levels and states
`primaire` official text; `secondaire` regulator guidance or commentary; `recherche_ia` found by sourced AI research,
not yet read in the official text; `non_verifie`. States: `a_verifier`, `ok` (re-read, unchanged), `change` (the page
text changed since last read: the decision moves to `a_reviser`), `injoignable`.

## Rules for agents
- Never mark a decision `decidee` or `appliquee` yourself. Report it as a proposal and wait for a named person.
- Search the register (`veritas chercher`) before asking a new question, and follow or explicitly contradict what is there.
- Prefer replacing a decision (`POST /api/decisions/<id>/remplacer`) to editing its substance.
- A decision with `avocat_requis` true is not applied before the lawyer's reading is recorded in the register.

## API (write calls need the header `X-Veritas-Cle`)
`GET /api/decisions?q=&projet=&statut=&risque=&juridiction=&avocat=` · `GET /api/decisions/<id>` (with history and
chain) · `GET /api/decisions/<id>/version/<n>` · `GET /api/echeances` · `GET /api/precedents?q=&projet=` ·
`GET /api/stats` · `GET /api/export.csv` · `GET /api/corpus` · `GET /api/corpus/chercher?q=&juridiction=` ·
`POST /api/decisions` · `PATCH /api/decisions/<id>` · `POST /api/decisions/<id>/valider` (needs `decideur`) ·
`POST /api/decisions/<id>/remplacer` · `POST /api/decisions/<id>/sources` · `POST /api/avis` · `POST /api/verifier-sources`.
