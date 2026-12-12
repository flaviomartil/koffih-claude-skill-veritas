# Veritas

One lawyer for every product you run. A Claude Code skill, a decision register and a small service that development
agents, websites and the owner all ask the same way, so the same question always gets the same answer and every
answer leaves a trace.

Veritas is a research and drafting aid, **not a law firm**. It says precisely when a human lawyer is required.

## What it does

- **Decides, with sources.** One firm decision per question, the article cited from the official text, a risk level
  (low, medium, high, critical), a confidence level, and a "lawyer required" flag with its reason.
- **Keeps a register.** Every decision is stored with its question, rejected options, sources and their reliability
  level, who validated it, when to review it, what replaced it. History is append-only (the database refuses
  updates and deletes). A web page filters and searches it; a CSV export is built in.
- **Never contradicts itself silently.** Before answering, it searches earlier decisions of the same project and
  flags a contradiction by id.
- **Never decides for you.** New decisions are `proposee`. An agent key can propose but cannot validate; only a
  named human turns a decision into `decidee`.
- **Reads the law, not memory.** A local corpus of official texts (Canada, Quebec, EU, UK, France) rebuilt from
  public sources with the date each text was read, plus capped, serial, sourced research through Perplexity.
- **Notices when the law moves.** It re-reads the source of each decision; a changed page moves the decision to
  `a_reviser`.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/koffih/claude-skill-veritas/main/install.sh | bash            # the skill and the CLI
curl -fsSL https://raw.githubusercontent.com/koffih/claude-skill-veritas/main/install.sh | bash -s -- --service   # plus the register service
python3 ~/.claude/skills/veritas/corpus/fetch.py        # build the corpus of official texts
```

The service listens on `127.0.0.1:8471`; expose it to your private network with a reverse proxy or
`tailscale serve --set-path /veritas http://127.0.0.1:8471/veritas`. Write calls need the `X-Veritas-Cle` header (keys
in `~/.config/veritas/cles.env`: `VERITAS_CLE_ADMIN` for the owner, `VERITAS_CLE_AGENTS` for agents). Perplexity keys
are optional (`VERITAS_PERPLEXITY_CLES`, daily cap `VERITAS_PLAFOND_JOUR_USD`, default 6).

## Use

```bash
veritas avis "Can we email developers whose address is public on their site?" --projet myapp --juridiction qc --domaine prospection
veritas chercher "consent email"
veritas decision VER-2026-0001
veritas valider VER-2026-0001 --par "Owner Name"       # a human decides
veritas corpus "article 6 consent" --juridiction qc
```

The French triggers of the skill (avocat, question juridique, Loi 25, RGPD, consentement, CGU, registre des decisions)
make Claude Code call it without being named.

## Corpus

Canada, Quebec, the European Union, the United Kingdom, France and the United States (federal) ship as a catalogue;
each user downloads the texts (`python3 corpus/fetch.py`, `python3 corpus/legi.py`). **Anyone can add a country**: one
line in `corpus/catalogue.d/` is enough for most official sites. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Layout

`SKILL.md` the skill · `references/` method, domain checklists, jurisdictions, register, credits · `service/` the
register, the server, the opinion pipeline, the corpus search · `corpus/` the catalogue, `corpus/sources/` one fetcher per file, `corpus/verifier_catalogue.py` (including
the French open-data dump) · `scripts/veritas` the client.

## Licence

MIT. Third-party ideas and their licences: `references/sources-and-credits.md`.
