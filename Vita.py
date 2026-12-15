import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://planetevita.fr/feed/"
LARGEUR = 40
NB_ARTICLES = 10

def minitel(txt):
    txt = txt.replace("’", "'").replace("«", '"').replace("»", '"')
    txt = txt.replace("œ", "oe").replace("–", "-")
    txt = unicodedata.normalize("NFKD", txt)
    txt = "".join(c for c in txt if ord(c) < 128)
    return re.sub(r"\s+", " ", txt).strip()

def lignes(txt):
    mots, out, cur = txt.split(), [], ""
    for m in mots:
        if len(cur) + len(m) + (1 if cur else 0) > LARGEUR:
            out.append(cur)
            cur = m
        else:
            cur = (cur + " " + m).strip()
    if cur:
        out.append(cur)
    return out

def balise_texte(ligne):
    # A_VERIFIER : remplacer par la vraie balise XMLint d'affichage de texte
    return f"<AFFICHE_TEXTE_A_VERIFIER>{ligne}</AFFICHE_TEXTE_A_VERIFIER>"

def main():
    req = urllib.request.Request(FEED, headers={"User-Agent": "vita-minitel"})
    data = urllib.request.urlopen(req, timeout=30).read()
    items = ET.fromstring(data).findall("./channel/item")[:NB_ARTICLES]

    out = ['<interpreteur url="http://www.minipavi.fr/XMLint/?xurl=" />',
           '<debut nom="sommaire" />',
           '<page nom="sommaire">',
           "<ecran>"]
    out += [balise_texte(l) for l in lignes("PLANETE VITA - Dernieres infos")]
    out.append(balise_texte(""))
    for it in items:
        date = parsedate_to_datetime(it.findtext("pubDate")).strftime("%d/%m")
        titre = minitel(it.findtext("title"))
        for l in lignes(f"{date} {titre}"):
            out.append(balise_texte(l))
        out.append(balise_texte(""))
    out += ["</ecran>", "</page>"]

    with open("vita.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(out))

main()
