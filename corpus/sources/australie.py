"""Australie : Federal Register of Legislation, legislation.gov.au. ref = l'identifiant de serie (ex. C2004A01214).
Le site est une application cliente : le texte n'est pas servi en HTML directement. On telecharge la compilation
en vigueur au format epub (zip de fichiers HTML) et on concatene les sections dans l'ordre de la table des matieres."""
import io, json, re, zipfile
from urllib.parse import quote
from commun import get, texte
NOM = "au"
# un article australien est une section numerotee ; dans le corps du texte l'en-tete est suivi du texte de la
# section, a la difference du sommaire (retire a la lecture) et des dates de promulgation (suivies d'un mois).
REPERE = r"(?m)^(\d+[A-Z]{0,2})\s+(?!(?:January|February|March|April|May|June|July|August|September|October|November|December)\b)[A-Z][a-z]"
API = "https://api.prod.legislation.gov.au/v1"
PUBLIC = "https://www.legislation.gov.au"

def _compilation(rid):
    """Identifiant de serie -> date de la compilation en vigueur, puis volumes epub disponibles."""
    v = json.loads(get(f"{API}/versions/find(titleId='{rid}',asAtSpecification='latest')"))
    start = v["start"][:10]
    q = (f"{API}/documents?$filter=" + quote(f"registerId eq '{v['registerId']}' and type eq 'Primary' and format eq 'Epub'")
         + "&$select=volumeNumber")
    vols = sorted(d["volumeNumber"] for d in json.loads(get(q))["value"])
    return start, vols or [0]

def _epub(url):
    z = zipfile.ZipFile(io.BytesIO(get(url, binaire=True)))
    opf = z.read("OEBPS/document.opf").decode("utf-8", "ignore")
    ordre = re.findall(r'idref="([^"]+\.html)"', opf) or sorted(n for n in z.namelist() if n.endswith(".html"))
    out = ""
    for n in ordre:
        h = z.read("OEBPS/" + n).decode("utf-8", "ignore")
        h = re.sub(r'<span class="CharSectno">\s*(\d+[A-Z]{0,2})\s*</span>', r"\nSECTNUM\1 ", h)  # numero de section reperable dans le texte brut
        h = re.sub(r'<p class="TOC\d">.*?</p>', "", h, flags=re.S)                            # sommaire : memes en-tetes que le corps
        out += texte(h) + "\n"
    # le sommaire est retire du HTML, donc un numero en tete de ligne suivi d'un titre est forcement une section
    return re.sub(r"(?m)^SECTNUM", "", out)

def lire(r):
    rid = r["ref"].strip()
    start, vols = _compilation(rid)
    base = f"{PUBLIC}/{rid}/{start}/{start}/text/original/epub"
    u = f"{PUBLIC}/{rid}/latest/text"
    if vols == [0]:
        return _epub(base), u
    return "".join(_epub(f"{base}/{v}") for v in vols), u
