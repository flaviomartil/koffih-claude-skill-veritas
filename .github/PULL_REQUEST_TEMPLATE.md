## What this adds
Jurisdiction and texts:

## Checklist
- [ ] Official publication only (government, parliament or gazette)
- [ ] `licence` column filled, with a link to the reuse terms
- [ ] `python3 -I corpus/verifier_catalogue.py` prints `ok`
- [ ] `python3 -I corpus/verifier_catalogue.py --en-ligne <id>` prints a sensible word and article count
- [ ] `python3 -I corpus/fetch.py <id>` then `veritas corpus "<phrase of the law>" --juridiction <name>` returns the right passage
- [ ] `python3 -I -m pytest -q tests` passes
- [ ] Row added to `references/jurisdictions.md`
- [ ] No text, database or secret committed (`corpus/texte/`, `corpus/corpus.db`, `corpus/brut/` stay local)

## What this does not cover
(Veritas flags a jurisdiction with partial coverage as "lawyer required": say what is missing.)
