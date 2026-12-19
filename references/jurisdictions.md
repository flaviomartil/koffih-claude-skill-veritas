# Jurisdictions: the official source to read, and how to reach it

The local corpus (`corpus/catalogue.tsv`, built by `corpus/fetch.py`) holds the texts below and records the date each
was fetched. A text in the corpus is a convenience, not an authority: for a decision at high risk, re-read the
article on the official site the same day.

| Jurisdiction | Official source | Notes |
|---|---|---|
| Quebec | LegisQuebec, `legisquebec.gouv.qc.ca/fr/document/lc/<CODE>` (CCQ-1991, P-40.1, P-39.1, S-31.1, C-11, N-1.1...) | Needs a browser user agent; answers 503 intermittently, retry with a pause |
| Canada (federal) | Justice Laws, `laws-lois.justice.gc.ca`; XML mirror `github.com/justicecanada/laws-lois-xml` | The host may not resolve from some servers: use the GitHub mirror |
| EU | EUR-Lex; fetch by CELEX number through `publications.europa.eu/resource/celex/<CELEX>` with `Accept: application/xhtml+xml` and `Accept-Language: fra` or `eng` | EUR-Lex pages answer 202 with an empty body to scripts; the publications office endpoint works. Older directives need `text/html` |
| France | Legifrance (PISTE API needs a key); open-data dump at `echanges.dila.gouv.fr/OPENDATA/LEGI/` (no key) | The dump is the full consolidated legislation; extract only the codes needed |
| United Kingdom | `legislation.gov.uk/<type>/<year>/<number>/data.xml` | Clean XML, no key |
| United States (federal, in corpus) | govinfo.gov, `content/pkg/USCODE-2023-title<N>/html/...` (public domain, 17 U.S.C. 105) | `uscode.house.gov` answers 404 to scripts from some servers; govinfo serves the same code |
| Switzerland | Fedlex, `fedlex.admin.ch`, official consolidated laws in French, German and Italian | The site is a JavaScript application: plain pages are an empty shell. Use the `ch` source, which queries the public SPARQL endpoint `fedlex.data.admin.ch/sparqlendpoint` for the consolidation in force and reads the full HTML under `fedlex.admin.ch/filestore/`; a guessed filestore address answers 200 with the shell, so a short text means a wrong address. Federal acts are outside copyright (art. 5 LDA) |
| OHADA (17 states) | `ohada.org` uniform acts, applied directly in member states | National laws still govern data protection, labour and tax |
| United States | Federal: `uscode.house.gov`, `ecfr.gov`; states: each legislature | State law dominates privacy, employment and consumer matters: always name the state |
| Case law | CanLII (Canada), BAILII (UK), Legifrance and Cour de cassation (France), CURIA (EU) | Use to see how a text was read |

## Quebec and Canada: instruments most often needed
Civil Code of Quebec; Consumer Protection Act (P-40.1); Act respecting the protection of personal information in
the private sector (P-39.1); Business Corporations Act (S-31.1); Act respecting the legal publicity of enterprises
(P-44.1); Charter of the French language (C-11); Charter of human rights and freedoms (C-12); Act respecting labour
standards (N-1.1); Act to establish a legal framework for information technology (C-1.1); Real estate brokerage Act
(C-73.2); federal PIPEDA, CASL (S.C. 2010 c. 23), Competition Act, Copyright Act, Trademarks Act, Criminal Code.

## EU and UK
GDPR; ePrivacy Directive; Digital Services Act; Digital Markets Act; Data Act; AI Act; Consumer Rights Directive;
Unfair Commercial Practices Directive; E-commerce Directive; NIS2. UK: Data Protection Act 2018 and UK GDPR,
Consumer Rights Act 2015, Companies Act 2006.

## OHADA and West Africa
Uniform Acts: general commercial law, commercial companies and economic interest groups, securities, collective
proceedings, arbitration (CCJA), accounting (SYSCOHADA), cooperatives, carriage, mediation. Data protection is
national (Togo law 2019-014, Benin Digital Code, Cote d'Ivoire law 2013-450, Senegal law 2008-12) with the Malabo
Convention as a frame. Corpus coverage is partial: every answer here relies on live sourced research and is
capped at medium confidence until the Uniform Act is read.

## Adding a jurisdiction
Add rows to `corpus/catalogue.tsv` (id, jurisdiction, title, source, reference, language), add a handler in
`corpus/fetch.py` if the source type is new, run `python3 corpus/fetch.py <id>`, and check `corpus/echecs.tsv`. A source
that cannot be fetched is recorded as a failure, never filled from memory.
