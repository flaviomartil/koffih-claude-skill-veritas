# Adding a country (or a text) to the Veritas corpus

Veritas answers from official texts it can quote. The corpus is open: anyone can add a jurisdiction. The repository
holds the **catalogue** (what to fetch) and the **fetchers** (how); the texts themselves are downloaded by each user,
never committed (`corpus/texte/`, `corpus/corpus.db` and `corpus/brut/` are ignored by git).

## Rules for a source

1. **Official publication only.** The government, parliament or an official gazette. Not a commercial database, not a
   Wikipedia mirror, not a law firm summary.
2. **Reuse must be allowed.** Put the licence or reuse terms, with a link, in the `licence` column. If you cannot
   find terms that allow automated download and reuse, do not add the text.
3. **Nothing invented.** A text that cannot be fetched is a failure written to `corpus/echecs.tsv`, never filled from
   memory or from a model.
4. **One id per text**, lower case: `<country or bloc>-<short name>` (`us-ccpa`, `br-lgpd`, `ke-dpa`).
5. **Language of the official text.** Do not translate. Put the language code in `langue`.

## The quickest way: one line in a catalogue file

Create `corpus/catalogue.d/<your-jurisdiction>.tsv` (one file per contributor, so pull requests never conflict):

```
id	juridiction	titre	source	ref	langue	licence
br-lgpd	Bresil	Lei Geral de Protecao de Dados (Lei 13.709/2018)	html	https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm	pt	Texte officiel, domaine public : <link to the terms>
```

`source` is one of the fetchers in `corpus/sources/`:

| source | `ref` is | Use it for |
|---|---|---|
| `html` | the full https address of an official HTML page | most countries: no code to write |
| `xml` | the full https address of an official XML file | gazettes that publish XML |
| `jc` `lq` `eurlex` `uk` `legi` | an identifier (see each file) | Canada, Quebec, EU, United Kingdom, France |

## When the site needs real code: write a source

Add one file to `corpus/sources/`. It is found automatically.

```python
"""Brazil: planalto.gov.br. ref = the law number."""
from commun import get, texte          # get() retries; texte() turns HTML into plain text, xml_texte() does XML
NOM = "br"                              # the value of the `source` column
def lire(r):                            # r = the catalogue row (a dict)
    u = f"https://www.planalto.gov.br/.../{r['ref']}.htm"
    return texte(get(u)), u             # (plain text, official address)
```

For a PDF-only source, extract the text in `lire` with a standard tool (`pdftotext`) and say so in the file header.

## Check it before you open a pull request

```bash
python3 -I corpus/verifier_catalogue.py                  # offline: columns, duplicate ids, known source, https, licence
python3 -I corpus/verifier_catalogue.py --en-ligne br-lgpd   # really fetches: length and number of articles
python3 -I corpus/fetch.py br-lgpd                       # indexes it
veritas corpus "a phrase from the law" --juridiction Bresil   # you should get the passage back
python3 -I -m pytest -q tests                            # the whole suite must pass
```

A pull request is ready when: the offline check says `ok`, the online check prints a sensible word and article count,
the search returns the right passage, and the `licence` cell links to the reuse terms.

## Also add the map entry

Add a row to `references/jurisdictions.md` (official source, how to reach it, traps such as a site that blocks
scripts), so the next person does not rediscover them. A jurisdiction with no text in the corpus must stay flagged
"lawyer required" in opinions: say in your pull request what your texts cover and what they do not.

## Wanted

OHADA uniform acts (17 African states), the United States state laws (privacy, employment: always name the state),
Brazil, India, Switzerland, Mexico, Australia, Singapore, the African data-protection laws. Open an issue before a large batch.
