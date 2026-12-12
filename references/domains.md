# Domains: what to check, where the answer lives

Each section lists the qualification question, the checks, the instruments to read, and the usual lawyer triggers.
Article numbers given here are pointers to confirm in the official text before they are cited (see `method.md`).

## 1. Contracts (review and drafting)
Qualify: consumer or business; adhesion contract or negotiated; services or employment; which side Veritas acts for.
Check, in this order: parties and capacity; scope and deliverables; term, renewal and exit; price, payment, late
fees and taxes; ownership of IP created and licensed; confidentiality; personal data (processing agreement when one
party processes for the other); warranties and disclaimers; liability cap and indemnity (what is uncapped); 
termination for cause and for convenience; assignment and change of control; governing law and forum; language
(Quebec: French first for adhesion contracts, Charter of the French language); notices; entire agreement.
Quebec anchors: Civil Code arts. on adhesion contracts (1379), abusive clauses (1437), exclusions of liability
(1474), employment vs service contracts (2085, 2098), non-competition (2089). Lawyer: counterparty-drafted
contract over a threshold of exposure, unlimited liability, IP assignment, exclusivity, long lock-in.

## 2. Terms of service, privacy policy, legal notices
Terms: who contracts, account rules, acceptable use, user content licence (scope, territory, duration, sub-licence,
removal), payments and refunds, liability, termination, governing law, how changes are notified and accepted
(a change binds only with notice and a real chance to refuse). Consumer law overrides any waiver.
Privacy policy: what is collected, why, legal basis or consent, retention, recipients and processors, transfers
outside the jurisdiction, rights and how to exercise them, contact of the person in charge, cookies and trackers,
minors, date of version. Publish where the data is collected. Legal notices: publisher identity, registration,
host, contact, and the elements required in the jurisdiction (Quebec enterprise registration, EU e-commerce
directive information requirements).

## 3. Personal data
Qualify: is it personal data (any information about an identifiable person, including business contact details in
most regimes); controller or processor; where the people are. 
Quebec: Act respecting the protection of personal information in the private sector (Law 25): person in charge
designated and published; privacy impact assessment before a project or a transfer outside Quebec; incident register
and notification to the Commission and the persons when serious injury risk; consent clear, specific, separate;
privacy by default; portability; notice of automated decision; destruction or anonymisation at end of use.
Canada federal: PIPEDA for cross-border and interprovincial commercial flows. EU/UK: GDPR (lawful basis art. 6,
information arts. 13-14, DPIA art. 35, processors art. 28, transfers chapter V, breach 72 hours art. 33, fines up
to 4 percent of turnover). Africa: national laws (Togo 2019-014, Benin Digital Code, Cote d'Ivoire 2013-450,
Senegal 2008-12) and the Malabo Convention: confirm by live research. 
Minors: consent of the parental authority under 14 in Quebec; the age varies by EU state (13 to 16).
Lawyer: a breach with risk of injury, a regulator's letter, health or biometric data, large-scale profiling.

## 4. Marketing, prospecting and anti-spam
Canada CASL (LCAP): a commercial electronic message needs consent (express, or implied under narrow rules), sender
identification and a working unsubscribe honoured within ten business days; a published address implies consent only
if the publication is conspicuous, carries no "no unsolicited messages" statement and the message relates to the
recipient's role. Penalties reach CAD 10 million per violation for a business. The burden of proof of consent is on
the sender: keep the evidence per recipient. EU: ePrivacy art. 13 and GDPR; business-to-business rules differ by
state. US: CAN-SPAM (opt-out), TCPA for calls and texts (prior express consent). 
Also: misleading advertising (Competition Act, Quebec Consumer Protection Act, EU unfair practices), testimonials and
influencers (disclose the relationship), publicity contests (Quebec requires filing and fees with the regulator),
advertising directed at children (prohibited in Quebec commercial advertising), comparative claims need proof on file.

## 5. Consumer and e-commerce
Qualify consumer vs business. Quebec Consumer Protection Act: distance contract mentions, refund and cancellation
rights, prohibited practices, no contracting out. EU Consumer Rights Directive: pre-contract information, 14-day
withdrawal (with exceptions for digital content once performance began with consent). Pricing must be total and
clear; subscriptions need clear renewal terms and an easy cancellation path. Payments: PCI DSS by contract; money
transmission and similar activities may need a licence (FINTRAC in Canada). Regulated activity check: real-estate
brokerage, travel agents, financial advice, health claims, legal advice, each can require a licence. Lawyer: a
regulated activity with no licence, or a regulator's inquiry.

## 6. Employment and contractors
Qualify: employee or independent contractor (control, tools, integration, exclusivity, risk of profit or loss);
misclassification is expensive. Quebec Act respecting labour standards: wage rules, notice or indemnity for
dismissal depending on seniority, psychological harassment duty (the employer must prevent and stop it), vacation,
statutory holidays, records. Federal workplaces: Canada Labour Code. Written non-competition must be limited in
time, place and type of work and justified by a legitimate interest. IP: the employer owns works made in the course
of employment under the Copyright Act; contractors keep their rights unless assigned in writing. Lawyer: any
dismissal, harassment complaint, accident at work, or collective issue.

## 7. Company, governance and finance
Choose the right instrument (Quebec Business Corporations Act, Canada Business Corporations Act, state corporation
law). Check: constitutive documents, directors' duties, resolutions signed and dated, shareholders' register,
annual enterprise registry update, unanimous shareholder agreements, transfers and share issuances, conflicts of
interest. Tax filings and sales tax go to an accountant skill; Veritas only flags the legal consequence. Lawyer:
financing, sale of the business, shareholder dispute, change of control.

## 8. Intellectual property and content
Copyright arises on creation; the author is the first owner unless employed; an assignment must be written and
signed; moral rights cannot be assigned, only waived. Trademarks: first to use or register depending on the
country; search before adopting a name or a logo. Patents: rarely a Veritas matter; flag and refer. Licences:
read the exact licence of any dataset, font, image or code (CC variants, open-source copyleft vs permissive,
attribution duties, "no derivatives" and "non commercial" restrictions block commercial reuse). Images and photos of
people need rights and consent. User-generated content: licence from the user, takedown procedure, safe-harbour
conditions. Lawyer: an infringement claim, a dispute over ownership, a trademark opposition.

## 9. Data sourcing, scraping and harvesting
Three separate legal questions, answer each: (1) Copyright: facts are free but original selection and
arrangement, photos, texts and logos are protected, so reproduction needs a licence or an exception (fair dealing
is narrow and purpose-bound). (2) Contract: the site's terms and robots rules can bind the scraper; breach is a
civil claim; bypassing access controls raises further issues (US CFAA, EU database right, Canadian anti-circumvention
rules). (3) Privacy: personal data does not become free to use because it is public; purpose, notice and
minimisation still apply, and "publicly available" is defined narrowly in Canadian law. Prefer official open
datasets under an open licence, record the licence per source, honour opt-outs, and keep a take-down path.
Lawyer: scraping of a competitor, of personal data at scale, or after a cease-and-desist.

## 10. Artificial intelligence
EU AI Act: prohibited practices, high-risk systems (employment, credit, education, essential services), transparency
duties (tell people they face an AI system or synthetic content), general-purpose model duties, with staggered dates
(read the current application calendar). Quebec: automated decision notice under Law 25. Everywhere: disclose AI
generated content where deception is possible, do not feed confidential or personal data to a provider without a
processing agreement and a transfer analysis, keep a log of what a model decided, never let a model give a final
legal, medical or financial decision without a human. Lawyer: high-risk use, biometric identification, children.

## 11. Disputes and notices
Limitation periods are short (Quebec general period is three years, Civil Code art. 2925; shorter for some claims):
record the date a right arose. A formal notice (mise en demeure) is a precondition for some remedies and must be
precise: facts, obligation, delay, consequence. Preserve evidence (screenshots with date, logs, contracts) at the
first sign of dispute and stop deleting. Never admit liability in writing without review. Small-claims courts have a
monetary ceiling: read the current figure in the Code of civil procedure. Lawyer: always once a claim, a regulator's
letter or a subpoena arrives.

## 12. Regulated sectors to check
Some activities are governed by a sector regulator and may need a licence to do what the product does: real-estate
listings and brokerage, event ticketing and promotion, fitness, dance and coaching services (consumer law, liability
waivers have limits, no medical claims), public-sector and municipal software (public procurement, access to
information), hospitality (local licensing), financial and legal services. For each, ask first which regulator
governs the activity and whether a licence is needed.
