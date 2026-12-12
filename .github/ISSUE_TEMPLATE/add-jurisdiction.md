---
name: Add a jurisdiction or a text
about: Propose or claim a country, state or bloc for the Veritas corpus
title: "Corpus: <jurisdiction>"
labels: corpus, help wanted
---

**Jurisdiction** (country, state, bloc):

**Texts to add** (law name, number, year):
- [ ]
- [ ]

**Official source** (government, parliament or gazette address):

**Reuse terms** (link to the licence or the legal notice that allows automated download and reuse):

**Format** (HTML page, XML, PDF only, API):

**Who is working on it?** (leave empty if you are only proposing it)

**Known traps** (site blocks scripts, needs a key, pages answer 503, language versions):

Before opening a pull request, read [CONTRIBUTING.md](https://github.com/koffih/claude-skill-veritas/blob/main/CONTRIBUTING.md) and run
`python3 -I corpus/verifier_catalogue.py` and `python3 -I -m pytest -q tests`.
