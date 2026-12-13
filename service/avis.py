"""Avis de Veritas : precedents du registre + textes officiels du corpus + recherche sourcee Perplexity, puis une
decision `proposee` inscrite au registre. Personne ne l'applique tant qu'un humain ne l'a pas validee."""
import json, os, re, datetime
import registre as R, corpus as K, perplexity as P

OFFICIELS = re.compile(r"legisquebec|laws-lois\.justice|justice\.gc\.ca|canada\.ca|eur-lex|europa\.eu|legifrance|legislation\.gov\.uk|cai\.gouv\.qc|priv\.gc\.ca|crtc\.gc\.ca|cnil\.fr|ico\.org\.uk|\.gouv\.", re.I)
JURID = {"qc": ["Quebec", "Canada"], "quebec": ["Quebec", "Canada"], "ca": ["Canada", "Quebec"], "canada": ["Canada", "Quebec"],
         "eu": ["Union europeenne"], "ue": ["Union europeenne"], "fr": ["France", "Union europeenne"], "france": ["France", "Union europeenne"],
         "uk": ["Royaume-Uni"], "": None}
CONSIGNE = ("Tu es Veritas, conseiller juridique d'une petite entreprise qui n'a pas d'avocat. Donne UNE decision ferme, pas une liste d'options. "
 "Reponds en francais, sans tiret cadratin. Chaque affirmation de droit cite son article et sa source primaire ; ce qui n'est pas verifie s'ecrit « non verifie ». "
 "Les extraits des textes officiels ci-dessous ont ete lus a la date indiquee : appuie-toi d'abord dessus, complete par ta recherche. "
 "Si une decision anterieure du registre est contredite par ta conclusion, dis-le dans CONTRADICTION. "
 "Format strict, une ligne par etiquette :\n"
 "DECISION: adopter | modifier | refuser | avocat, puis la decision en une ou deux phrases\n"
 "RISQUE: faible | moyen | eleve | critique (risque juridique ou financier si on applique)\n"
 "CONFIANCE: haute | moyenne | faible\n"
 "AVOCAT: oui | non, puis pourquoi en une phrase (oui quand un litige est engage ou menace, qu'une sanction penale ou reglementaire est possible, ou que l'erreur coute plus qu'une consultation)\n"
 "OPTIONS: deux ou trois options ecartees, separees par des points-virgules, chacune avec la raison du rejet\n"
 "JUSTIFICATION: trois a huit phrases, articles cites\n"
 "A VERIFIER: une action concrete apres mise en oeuvre\n"
 "REVISION: ce qui rendrait cette decision caduque (loi en cours de modification, jurisprudence attendue)\n"
 "CONTRADICTION: aucune, ou l'identifiant de la decision contredite")
def champ(t, nom):
    m = re.search(r"^[\W_]*%s\s*:\s*(.+?)(?=^[\W_]*(?:DECISION|RISQUE|CONFIANCE|AVOCAT|OPTIONS|JUSTIFICATION|A VERIFIER|REVISION|CONTRADICTION)\s*:|\Z)" % nom, t, re.S | re.M | re.I)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "domains.md")
MOTS_DOMAINES = {1: "contrat clause cession avenant", 2: "cgu conditions confidentialite mentions politique", 3: "donnees personnelles renseignements loi 25 rgpd cookies consentement mineur",
  4: "prospection courriel infolettre pourriel lcap marketing publicite concours", 5: "consommateur commerce remboursement abonnement paiement licence courtage", 6: "employe salarie contractuel travailleur embauche licenciement",
  7: "societe actionnaire administrateur resolution gouvernance", 8: "droit auteur marque photo logo licence image contenu", 9: "scraping moissonnage annuaire collecter republier extraire sources donnees",
  10: "intelligence artificielle ia modele automatise", 11: "litige mise en demeure poursuite prescription reclamation", 12: "immobilier courtage evenement billetterie sante coaching"}
def sections(question, domaine, n=2):
    """Les listes de controle de references/domains.md qui correspondent a la question : le moteur les recoit comme points obligatoires."""
    if not os.path.exists(REF): return ""
    txt = open(REF, encoding="utf-8").read()
    parts = {int(m.group(1)): m.group(0) for m in re.finditer(r"^## (\d+)\..*?(?=^## \d+\.|\Z)", txt, re.S | re.M)}
    mots = set(re.findall(r"\w{3,}", (question + " " + domaine).lower()))
    score = sorted(((len(mots & set(w.split())), k) for k, w in MOTS_DOMAINES.items()), reverse=True)
    pick = [k for s, k in score if s > 0][:n]
    return "\n\n".join(parts[k] for k in pick if k in parts)
def preparer(question, projet, juridiction="", contexte="", domaine=""):
    c = R.connect()
    try: prec = R.precedents(c, question + " " + contexte, projet=projet)
    finally: c.close()
    pas = K.chercher(question + " " + contexte, JURID.get(juridiction.lower(), None))
    bloc = ""
    if prec: bloc += "DECISIONS ANTERIEURES DU REGISTRE (a respecter ou a contredire explicitement) :\n" + "\n".join(
        f"- {d['id']} [{d['statut']}, {d['projet']}] {d['titre']} : {d['decision'][:400]}" for d in prec) + "\n\n"
    if pas: bloc += "EXTRAITS DES TEXTES OFFICIELS (corpus local) :\n" + "\n\n".join(
        f"[{p['titre']} | lu le {p['lu_le']} | {p['url']}]\n{p['extrait']}" for p in pas) + "\n\n"
    pts = sections(question + " " + contexte, domaine)
    if pts: bloc += "POINTS OBLIGATOIRES A EXAMINER (liste de controle du domaine ; traite chacun ou ecarte-le avec une raison) :\n" + pts + "\n\n"
    q = (f"Projet : {projet}. Juridiction visee : {juridiction or 'a determiner'}. Domaine : {domaine or 'a determiner'}.\n"
         f"{('Contexte : ' + contexte) if contexte else ''}\n\n{bloc}Question : {question}\n\n{CONSIGNE}")
    return q, prec, pas
def coherence(verdict, justification, contre, prec):
    """Regle de coherence : un verdict qui differe d'un precedent proche du meme projet doit etre declare (identifiant dans
    CONTRADICTION) ; sinon on reprend le verdict du precedent. Rend (verdict, justification, note)."""
    ids = set(re.findall(r"[A-Z]{3}-\d{4}-\d{4}", contre or ""))
    diff = [d for d in prec if d.get("verdict") and d["verdict"] != verdict]
    if not diff: return verdict, justification, ""
    declares = [d for d in diff if d["id"] in ids]
    if len(declares) == len(diff):
        note = "Diverge de " + ", ".join(d["id"] for d in diff) + " : " + contre
        return verdict, note + "\n" + justification, note
    d = diff[0]; note = f"Verdict aligne sur {d['id']} ({d['verdict']}) : le modele proposait {verdict} sans declarer la divergence."
    return d["verdict"], note + "\n" + justification, note
def niveau(url): return "primaire" if OFFICIELS.search(url or "") else "recherche_ia"
def avis(question, projet, juridiction="", contexte="", domaine="", demandeur="inconnu", a_blanc=False):
    q, prec, pas = preparer(question, projet, juridiction, contexte, domaine)
    if a_blanc: return {"a_blanc": True, "prompt": q, "precedents": [d["id"] for d in prec], "extraits": [{k: p[k] for k in ("titre", "ref", "url")} for p in pas]}
    r = P.interroger(q); t = r["texte"]
    dec = champ(t, "DECISION")
    if not dec: raise RuntimeError("reponse hors format, rien n'est inscrit : " + t[:200])
    risque = (champ(t, "RISQUE").split(" ")[0].strip(".,").lower().replace("é", "e"))
    conf = (champ(t, "CONFIANCE").split(" ")[0].strip(".,").lower())
    if not pas and conf == "haute": conf = "moyenne"   # aucun texte officiel lu dans le corpus : la confiance est plafonnee
    av = champ(t, "AVOCAT"); contre = champ(t, "CONTRADICTION")
    ids = re.findall(r"[A-Z]{3}-\d{4}-\d{4}", contre)
    verdict0 = dec.split(" ")[0].strip(".:,").lower()
    verdict, justif, note_coh = coherence(verdict0, champ(t, "JUSTIFICATION"), contre, prec)
    if verdict != verdict0: dec = verdict + dec[len(dec.split(" ")[0]):]
    srcs = [{"citation": f"{p['titre']} (corpus, ref. {p['ref'] or 'n/a'})", "url": p["url"], "lu_le": p["lu_le"], "niveau": "primaire", "etat": "ok", "verifie_le": p["lu_le"]} for p in pas[:4]]
    vus = {s["url"] for s in srcs}
    for s in r["sources"]:
        if s["url"] and s["url"] not in vus:
            vus.add(s["url"]); srcs.append({"citation": s.get("titre") or "", "url": s["url"], "lu_le": datetime.date.today().isoformat(), "niveau": niveau(s["url"])})
    c = R.connect()
    try:
        d = R.creer(c, {"projet": projet, "titre": question.strip().split("\n")[0][:160], "question": question, "contexte": contexte,
            "juridiction": juridiction, "domaine": domaine, "statut": "proposee", "decision": dec, "verdict": verdict,
            "options": [o.strip() for o in champ(t, "OPTIONS").split(";") if o.strip()], "justification": justif,
            "risque": risque if risque in R.RISQUES else "moyen", "confiance": conf if conf in ("faible", "moyenne", "haute") else "moyenne",
            "avocat_requis": av.lower().startswith("oui"), "avocat_motif": re.sub(r"^oui[\s,.:;]*(?:car\s+)?", "", av, flags=re.I) if av.lower().startswith("oui") else "",
            "auteur": "veritas", "origine": f"avis demande par {demandeur}", "cout_usd": r["cout_usd"],
            "actions": [{"texte": champ(t, "A VERIFIER"), "fait": False}] if champ(t, "A VERIFIER") else [],
            "declencheur_revision": champ(t, "REVISION"), "depend_de": [i for i in ids if R.get(c, i)],
            "tags": [x for x in (projet, juridiction, domaine) if x], "sources": srcs}, "veritas")
        c.execute("INSERT INTO consultations(date,projet,demandeur,question,decisions_citees,cout_usd,reponse) VALUES(?,?,?,?,?,?,?)",
                  (R.now(), projet, demandeur, question, json.dumps([d["id"]] + [p["id"] for p in prec]), r["cout_usd"], t)); c.commit()
        contradiction = bool(ids) or (contre and not contre.lower().startswith("aucune"))
        return {"id": d["id"], "decision": d["decision"], "risque": d["risque"], "confiance": d["confiance"], "avocat_requis": d["avocat_requis"],
                "avocat_motif": d["avocat_motif"], "statut": "proposee", "a_valider_par_un_humain": True, "contradiction": contre if contradiction else "", "coherence": note_coh,
                "precedents": [p["id"] for p in prec], "sources": len(srcs), "cout_usd": r["cout_usd"],
                "lien": f"/veritas/#{d['id']}"}
    finally: c.close()
