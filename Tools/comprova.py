#!/usr/bin/env python3
"""Avisa si el web no diu el mateix que assets/app.js, o que l'App Store.

Amb JavaScript, app.js reescriu la pàgina amb STORE_LINKS i l'I18N; sense
(o abans que s'executi, o per a un cercador) es llegeix l'HTML tal com és.
Si no diuen el mateix, qui no té JavaScript veu una altra cosa. Mira els
.html de l'arrel del web i avisa de:

  - un botó de la botiga sense l'enllaç de STORE_LINKS, o una app sense
    enllaç que no porta is-soon (sortiria un botó que no va enlloc);
  - un «aviat» de la carta que ja no toca, o que hi falta;
  - el que applyLang reescriu (data-i18n, data-i18n-alt, data-i18n-aria,
    el títol, el lang i el botó CA/EN) quan no és el de l'I18N anglès, o
    quan la clau no hi és en tots dos idiomes;
  - una pàgina que no és a sitemap.xml, en anglès i en català (?lang=ca), o
    una adreça del sitemap que no és cap pàgina;
  - qualsevol cosa que el web desi al navegador que no sigui la llengua
    (LANG_KEY), perquè la privadesa diu que no en recorda res més.

I pregunta a l'App Store quines apps nostres es venen ara mateix (la consulta
pública d'Apple, sense claus): avisa si n'hi ha cap que el web no enllaça,
encara que hagi sortit sola, i si STORE_LINKS en porta cap que no es ven.

Ús: python3 Tools/comprova.py [--sense-botiga]. Torna 0 si tot quadra, 1 si
no, i 2 si no sap llegir app.js o no pot preguntar a la botiga.
"""

import argparse
import json
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent
SITE = "https://mintacafe.com/"
# El fitxer amb què Google Search Console sap que el web és nostre (David, 17/12/2026). No és cap pàgina: ni es
# llegeix com una, ni va al sitemap. S'hi ha de quedar, o Google deixa de veure'l com a nostre.
VERIFICATION = re.compile(r"google[0-9a-f]+\.html")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "source", "track", "wbr"}
WORD = re.compile(r"\w+")

# Les apps de Minta Cafè que es venen ara mateix, de totes les plataformes
# (iPhone, Mac i Apple TV), i només aquestes: així no cal saber el número de
# les que encara no hi són. A la botiga dels EUA, com els enllaços.
LOOKUP = "https://itunes.apple.com/lookup?id=6795101678&entity=software&country=us&limit=200"

# Les que ja es venen i que el web encara no enllaça, a posta, i per què. El
# guió les esmenta cada vegada, sense fallar; quan s'enllacin, o si deixen de
# vendre's, falla perquè les treguis d'aquí.
WAITING = {
    # David, 15/12/2026: «per ara posa una excepció».
    "vistes": "l'Apple TV ja la ven, però el panell diu «Apple TV i iPad», i l'iPad "
              "encara no hi és",
}


def js_object(source, name):
    """El literal `const <name> = {…};` d'app.js, passat a JSON i llegit."""
    i = source.index(f"const {name} = ") + len(f"const {name} = ")
    out, depth = [], 0
    while True:
        c = source[i]
        if c == '"':                                  # una cadena, sencera
            j = i + 1
            while source[j] != '"':
                j += 2 if source[j] == "\\" else 1
            out.append(source[i:j + 1])
            i = j + 1
        elif source.startswith("//", i):              # els comentaris, fora
            i = source.index("\n", i)
        elif source.startswith("/*", i):
            i = source.index("*/", i) + 2
        elif c.isalpha() or c == "_":                 # clau sense cometes
            j = WORD.match(source, i).end()
            out.append(json.dumps(source[i:j]))
            i = j
        else:
            if c in "}]":                             # la coma del final, fora
                while out[-1].isspace():
                    out.pop()
                if out[-1] == ",":
                    out.pop()
            depth += (c in "{[") - (c in "}]")
            out.append(c)
            i += 1
            if depth == 0:
                return json.loads("".join(out))


class Page(HTMLParser):
    """Cada element, amb la línia, els atributs, el text i els de sobre."""

    def __init__(self, path):
        super().__init__()
        self.open, self.elements = [], []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        el = {"tag": tag, "attrs": dict(attrs), "line": self.getpos()[0],
              "up": self.open[::-1], "text": []}
        self.elements.append(el)
        if tag not in VOID:
            self.open.append(el)

    def handle_endtag(self, tag):
        if any(el["tag"] == tag for el in self.open):
            while self.open.pop()["tag"] != tag:
                pass

    def handle_data(self, data):
        for el in self.open:
            el["text"].append(data)


def flat(text):
    return " ".join((text or "").split())


def classes(el):
    return (el["attrs"].get("class") or "").split()


def above(el, test):
    """El primer de sobre que passa `test`, o None."""
    return next((up for up in el["up"] if test(up)), None)


def bindings(el, title_key):
    """(clau, el que diu l'HTML, què és) per a cada cosa que applyLang reescriu."""
    a, text = el["attrs"], "".join(el["text"])
    if "data-i18n" in a:
        yield a["data-i18n"], text, "el text"
    if "data-i18n-alt" in a:
        yield a["data-i18n-alt"], a.get("alt"), "l'alt"
    if "data-i18n-aria" in a:
        yield a["data-i18n-aria"], a.get("aria-label"), "l'aria-label"
    if el["tag"] == "html":
        yield "html.lang", a.get("lang"), "el lang"
    if el["tag"] == "title" and above(el, lambda up: up["tag"] == "head"):
        yield title_key, text, "el títol"
    if a.get("id") == "langToggle":
        yield "lang.aria", a.get("aria-label"), "l'aria-label"
    if "lang__flip" in classes(el):
        yield "lang.toggle", text, "el text"


def html_problems(path, links, i18n, buttons):
    """El que la pàgina no diu com app.js. Compta els botons de cada app a `buttons`."""
    page, problems, texts = Page(path), [], 0
    root = next((el for el in page.elements if el["tag"] == "html"), None)
    title_key = root["attrs"].get("data-title-key", "html.title") if root else "html.title"
    soon_dishes = {id(above(el, lambda up: "dish" in classes(up)))
                   for el in page.elements if "dish__soon" in classes(el)}

    def say(el, message):
        problems.append(f"{path.name}:{el['line']}: {message}")

    for el in page.elements:
        a = el["attrs"]

        # La botiga: la caixa, l'enllaç i l'«aviat» de la carta.
        if "data-store" in a:
            key = a["data-store"]
            buttons[key] += 1
            if key not in links:
                say(el, f"«{key}» no és a STORE_LINKS (assets/app.js): "
                        "l'app.js no sabrà quin enllaç posar-hi.")
            elif links[key] and "is-soon" in classes(el):
                say(el, f"{key}: la caixa porta is-soon, però STORE_LINKS ja hi té "
                        "l'enllaç. Sense JavaScript diria que surt aviat d'una app "
                        "que ja és a la botiga: treu-li is-soon.")
            elif not links[key] and "is-soon" not in classes(el):
                say(el, f"{key}: STORE_LINKS no hi té enllaç, i a la caixa li falta "
                        "is-soon. Sense JavaScript sortiria un botó que no porta "
                        "enlloc: afegeix-li la classe is-soon.")
        if "data-store-link" in a:
            box = above(el, lambda up: "data-store" in up["attrs"])
            url = box and links.get(box["attrs"]["data-store"])
            if not box:
                say(el, "un data-store-link fora de cap data-store: "
                        "l'app.js no l'omplirà mai.")
            elif url and a.get("href") != url:
                say(el, f"{box['attrs']['data-store']}: el botó porta a "
                        f"«{a.get('href')}», i STORE_LINKS diu «{url}». Sense "
                        "JavaScript no aniria a la botiga: posa-hi aquest href.")
        if "dish" in classes(el) and (a.get("href") or "").lstrip("#") in links:
            key = a["href"].lstrip("#")
            if links[key] and id(el) in soon_dishes:
                say(el, f"{key}: a la carta diu «aviat», però STORE_LINKS ja hi té "
                        "l'enllaç: treu-li el <small class=\"dish__soon\">.")
            elif not links[key] and id(el) not in soon_dishes:
                say(el, f"{key}: STORE_LINKS encara no hi té enllaç, i a la carta "
                        "li falta l'«aviat»: <small class=\"dish__soon\" "
                        "data-i18n=\"tag.soon\">soon</small> al costat del nom.")

        # Els textos: l'HTML ha de dir el mateix que l'I18N anglès.
        for key, static, what in bindings(el, title_key):
            texts += 1
            missing = [lang for lang in ("en", "ca") if key not in i18n[lang]]
            if missing:
                langs = " ni ".join({"en": "l'anglès", "ca": "el català"}[m] for m in missing)
                say(el, f"«{key}» no és a l'I18N d'app.js ({langs}): afegeix-l'hi, "
                        "o corregeix la clau.")
            elif flat(static) != flat(i18n["en"][key]):
                say(el, f"{key}: {what} de l'HTML no és el de l'I18N anglès.\n"
                        f"    HTML: {flat(static) or '(res)'}\n"
                        f"    I18N: {flat(i18n['en'][key])}")
    return problems, texts


def on_sale():
    """{número: app} de les apps nostres que l'App Store ven ara mateix."""
    with urllib.request.urlopen(LOOKUP, timeout=30) as response:
        results = json.load(response)["results"]
    return {str(app["trackId"]): app for app in results if app.get("wrapperType") == "software"}


def app_id(url):
    """El número de l'app d'un enllaç de la botiga (…/id6795101676)."""
    match = re.search(r"/id(\d+)", url)
    return match.group(1) if match else None


def store_link(app):
    """L'enllaç de l'app com el porta STORE_LINKS: el de la botiga, sense ?uo=4."""
    parts = urllib.parse.urlsplit(app["trackViewUrl"])
    query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query) if k != "uo"]
    return urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))


def key_of(name):
    """La clau del web d'un nom de la botiga: «Confitura: Fruit Jam» és confitura."""
    plain = unicodedata.normalize("NFKD", name.split(":")[0]).encode("ascii", "ignore").decode()
    return "".join(plain.lower().split())


def store_problems(links, buttons, live):
    """(problemes, notes): el que la botiga ven i el web no enllaça, el que el web
    enllaça i no es ven, i les de WAITING, que s'esperen a posta."""
    problems, notes, selling = [], [], set()
    linked = {app_id(url): key for key, url in links.items() if url}
    for number, app in sorted(live.items()):
        url, since = store_link(app), app.get("releaseDate", "")[:10]
        key = linked.get(number) or key_of(app["trackName"])
        selling.add(key)
        if key not in links:
            problems.append(f"{app['trackName']} es ven des del {since}, i el web no en diu "
                            f"res: no és a STORE_LINKS. L'enllaç és «{url}»; vegeu «Afegir "
                            "una app» al README.")
            continue
        if not links[key] and key in WAITING:
            notes.append(f"{key} es ven des del {since}, i el web encara no l'enllaça: "
                         f"{WAITING[key]}. Quan l'enllacis («{url}»), treu-la de WAITING "
                         "(Tools/comprova.py).")
            continue
        if not links[key]:
            problems.append(f"{key}: es ven des del {since}, i el web encara diu que surt "
                            f"aviat. Posa «{url}» a STORE_LINKS i a l'href dels seus botons, "
                            "i treu-ne els is-soon i l'«aviat» de la carta.")
        elif links[key] != url:
            problems.append(f"{key}: STORE_LINKS hi té «{links[key]}», i la botiga diu "
                            f"«{url}»: posa-hi el de la botiga.")
        if not buttons[key]:
            problems.append(f"{key}: es ven, però l'HTML no en té cap botó de la botiga "
                            f"(data-store=\"{key}\").")
    for key, url in links.items():
        if url and app_id(url) not in live:
            problems.append(f"{key}: STORE_LINKS hi té «{url}», però la botiga no la ven: "
                            "el botó portaria a una pàgina que no és. Si ja no es ven, "
                            "treu-ne l'enllaç.")
    for key in WAITING:
        if links.get(key):
            problems.append(f"{key}: ja s'enllaça, i encara és a WAITING (Tools/comprova.py): "
                            "treu-la'n, o si mai es tornés a perdre l'enllaç no avisaria.")
        elif key not in selling:
            problems.append(f"{key}: és a WAITING (Tools/comprova.py), però la botiga no "
                            "la ven: treu-la'n.")
    return problems, notes


# El que desa alguna cosa al navegador. La privadesa (privacy.p4, David 17/12/2026) diu que la web hi
# recorda la llengua triada «i res més»: localStorage.setItem(LANG_KEY, …) i prou.
KEEPS = re.compile(r"localStorage\.setItem\(\s*([^,)]*)|sessionStorage|document\.cookie|indexedDB|"
                   r"caches\.open|serviceWorker")


def storage_problems():
    """Res del web desa res al navegador, tret de la llengua."""
    found = []
    for path in sorted(WEB.rglob("*.js")) + sorted(WEB.rglob("*.html")):
        if ".git" in path.parts:
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in KEEPS.finditer(line):
                if (match.group(1) or "").strip() == "LANG_KEY":
                    continue
                found.append(f"{path.relative_to(WEB)}:{number}: desa alguna cosa al navegador "
                             f"({match.group(0).strip()}), i la privadesa diu que només hi recorda la "
                             "llengua (privacy.p4)")
    return found


def sitemap_problems(pages):
    """Cada pàgina de l'arrel, en anglès i en català, és a sitemap.xml, i el sitemap no porta res més."""
    path = WEB / "sitemap.xml"
    try:
        listed = {loc.text.strip() for loc in ET.parse(path).getroot().iter(
            "{http://www.sitemaps.org/schemas/sitemap/0.9}loc") if loc.text}
    except (OSError, ET.ParseError) as error:
        return [f"sitemap.xml: no el sé llegir ({error})"]
    wanted = set()
    for page in pages:
        url = SITE if page.name == "index.html" else SITE + page.name
        wanted |= {url, url + "?lang=ca"}
    return ([f"sitemap.xml: hi falta {url}" for url in sorted(wanted - listed)]
            + [f"sitemap.xml: {url} no és cap pàgina del web" for url in sorted(listed - wanted)])


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--sense-botiga", action="store_true",
                        help="no preguntis a l'App Store: només l'HTML amb app.js")
    args = parser.parse_args()

    js = (WEB / "assets" / "app.js").read_text(encoding="utf-8")
    try:
        links, i18n = js_object(js, "STORE_LINKS"), js_object(js, "I18N")
    except (ValueError, IndexError) as error:
        print(f"No sé llegir STORE_LINKS o l'I18N d'assets/app.js ({error}). Aquest guió "
              "espera `const STORE_LINKS = {…};` i `const I18N = {…};` amb les cadenes "
              "entre cometes dobles.")
        return 2

    pages = sorted(path for path in WEB.glob("*.html") if not VERIFICATION.fullmatch(path.name))
    problems, buttons, texts = [], Counter(), 0
    for path in pages:
        found, count = html_problems(path, links, i18n, buttons)
        problems += found
        texts += count
    sitemap = sitemap_problems(pages)
    keeps = storage_problems()

    store, notes, live = [], [], None
    if not args.sense_botiga:
        try:
            live = on_sale()
        except (OSError, ValueError, KeyError) as error:
            print(f"No he pogut preguntar a l'App Store quines apps es venen ({error}). "
                  "Torna-ho a provar d'aquí a una estona, o passa --sense-botiga per "
                  "mirar només l'HTML.")
            return 2
        found, notes = store_problems(links, buttons, live)
        store = [f"App Store: {problem}" for problem in found]
        for note in notes:
            print(f"App Store, a posta: {note}")

    names = ", ".join(path.name for path in pages)
    if problems or store or sitemap or keeps:
        print("\n".join(problems + sitemap + keeps + store))
        total = len(problems) + len(sitemap) + len(keeps) + len(store)
        why = []
        if problems:
            why.append("L'HTML és el que es veu sense JavaScript, i abans que s'executi, i "
                       "el que llegeixen els cercadors: ha de dir el mateix que app.js.")
        if sitemap:
            why.append("El sitemap diu als cercadors quines pàgines hi ha: hi han de ser "
                       "totes, en les dues llengües, i res més.")
        if keeps:
            why.append("Si el web ha de recordar alguna cosa més, primer cal canviar la "
                       "privadesa (privacy.p4, als dos idiomes) i després treure-ho d'aquí.")
        if store:
            why.append("El web ha de dur a la botiga tot el que s'hi ven, i res que no "
                       "s'hi vengui.")
        count = "1 cosa no quadra" if total == 1 else f"{total} coses no quadren"
        print(f"\n{count} ({names}). " + " ".join(why))
        return 1
    linked = sum(1 for url in links.values() if url)
    sold = "" if live is None else f", i els {linked} enllaços amb el que ven l'App Store"
    print(f"Tot quadra: {sum(buttons.values())} botons de la botiga i {texts} textos amb "
          f"app.js ({names}), les {len(pages)} pàgines al sitemap, només la llengua al navegador{sold}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
