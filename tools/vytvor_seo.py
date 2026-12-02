"""Pripravi web pre vyhladavace (Google, Bing, Seznam...).

Z docs/menu.json:
  - predvykresli karty jedal priamo do docs/index.html (medzi <!--JEDLA--> a <!--/JEDLA-->),
    aby vyhladavac videl cele menu aj bez JavaScriptu; JavaScript ich po nacitani prekresli rovnako,
  - vlozi strukturovane data schema.org (Restaurant + Menu) medzi <!--JSONLD--> a <!--/JSONLD-->,
  - zapise docs/sitemap.xml (robots.txt v podpriecinku github.io nema ucinok,
    sitemap sa odosiela cez Google Search Console / Bing Webmaster Tools).
Pouzitie: python tools/vytvor_seo.py   (spustit po tools/orez_fotiek.py)
"""
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

KOREN = Path(__file__).resolve().parent.parent
DOCS = KOREN / "docs"
URL = "https://michalbobus.github.io/phong-nam-menu/"

TYPY = {
    "polievka": ("Polievky", "var(--c-polievka)"),
    "bun": ("Rezance bún", "var(--c-bun)"),
    "wok": ("Wok a ryža", "var(--c-wok)"),
    "salat": ("Šaláty", "var(--c-salat)"),
    "banhcuon": ("Ryžové rolky", "var(--c-banhcuon)"),
    "predjedlo": ("Predjedlá", "var(--c-predjedlo)"),
}

e = lambda s: html.escape(str(s), quote=True)


def cislo(j):
    if "poradie" in j:
        return j["poradie"]
    m = re.match(r"\d+", j["c"])
    return int(m.group()) if m else 9999


def cena(j):
    t = f"{j['cena']:g}".replace(".", ",")
    return f"{t} €" + (" (?)" if j.get("cena_neista") else "")


def chili(p):
    if p == "0":
        return "nepálivé"
    n = int(p[-1])
    return f'<span class="chili">{"🌶" * n}</span> {"mierne" if p == "0–1" else "jemne"}'


def karta(j, i):
    nazov, farba = TYPY[j["typ"]]
    pozn = f'<span class="stitok pozor">{e(j["pozn"])}</span>' if j.get("pozn") else ""
    c = "bez č." if j["c"] == "—" else "č. " + e(j["c"])
    return f'''<article class="jedlo" style="animation-delay:{min(i, 12) * 25}ms" id="j-{e(j["c"])}">
    <div class="obr"><img src="{j["obrazok"]}" alt="{e(j["sk"])}" loading="lazy">
      <span class="cislo">{c}</span>
      <span class="porcia-st">{j["porcia"]}</span>
      <span class="cena">{cena(j)}</span></div>
    <div class="telo">
      <div class="orig">{e(j["orig"])}</div>
      <h3>{e(j["sk"])}</h3>
      <p class="popis">{e(j["popis"])}</p>
      <div class="stitky">
        <span class="stitok typ" style="background:{farba}">{nazov}</span>
        <span class="stitok">{e(j["maso"])}</span>
        <span class="stitok">{chili(j["palivost"])}</span>
        {pozn}
      </div>
    </div></article>'''


def jsonld(data, jedla):
    sekcie = []
    for typ, (nazov, _) in TYPY.items():
        polozky = [{
            "@type": "MenuItem",
            "name": f'{j["orig"].replace(" (?)", "")} – {j["sk"]}',
            "description": j["popis"],
            "image": URL + j["obrazok"],
            "offers": {"@type": "Offer", "price": f'{j["cena"]:.2f}', "priceCurrency": "EUR"},
        } for j in jedla if j["typ"] == typ]
        if polozky:
            sekcie.append({"@type": "MenuSection", "name": nazov, "hasMenuItem": polozky})
    p = data["podnik"]
    graf = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": URL,
                "url": URL,
                "name": "Phong Nam menu po slovensky",
                "inLanguage": "sk",
                "description": "Neoficiálny slovenský preklad menu vietnamského bistra Phong Nam "
                               "na trhovisku Miletičova v Bratislave.",
                "about": {"@id": URL + "#bistro"},
                "mainEntity": {"@id": URL + "#menu"},
            },
            {
                "@type": "Restaurant",
                "@id": URL + "#bistro",
                "name": "Phong Nam Bistro",
                "servesCuisine": "Vietnamská",
                "priceRange": "€",
                "telephone": p["telefon"].replace(" ", ""),
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "Trhovisko Miletičova",
                    "addressLocality": "Bratislava-Ružinov",
                    "addressCountry": "SK",
                },
                "openingHoursSpecification": [
                    {"@type": "OpeningHoursSpecification",
                     "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                     "opens": "09:00", "closes": "19:00"},
                    {"@type": "OpeningHoursSpecification",
                     "dayOfWeek": "Saturday", "opens": "09:00", "closes": "17:00"},
                ],
                "sameAs": [p["instagram"], p["facebook"]],
                "hasMenu": {"@id": URL + "#menu"},
            },
            {
                "@type": "Menu",
                "@id": URL + "#menu",
                "name": "Menu Phong Nam po slovensky",
                "inLanguage": "sk",
                "hasMenuSection": sekcie,
            },
        ],
    }
    text = json.dumps(graf, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{text}\n</script>'


def vloz(s, znacka, obsah):
    vzor = re.compile(rf"<!--{znacka}-->.*?<!--/{znacka}-->", re.S)
    if not vzor.search(s):
        raise SystemExit(f"V index.html chýba značka <!--{znacka}-->")
    return vzor.sub(lambda _: f"<!--{znacka}-->\n{obsah}\n<!--/{znacka}-->", s, count=1)


def main():
    data = json.loads((DOCS / "menu.json").read_text(encoding="utf-8"))
    jedla = sorted(data["jedla"], key=cislo)
    stranka = DOCS / "index.html"
    s = stranka.read_text(encoding="utf-8")
    karty = "\n".join(karta(j, i) for i, j in enumerate(jedla))
    s = vloz(s, "JEDLA", f'<div class="mriezka">{karty}</div>')
    s = vloz(s, "JSONLD", jsonld(data, jedla))
    stranka.write_text(s, encoding="utf-8", newline="\n")

    dnes = date.today().isoformat()
    obrazky = "\n".join(
        f"    <image:image><image:loc>{URL}{j['obrazok']}</image:loc></image:image>" for j in jedla)
    (DOCS / "sitemap.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
  <url>
    <loc>{URL}</loc>
    <lastmod>{dnes}</lastmod>
{obrazky}
  </url>
</urlset>
''', encoding="utf-8", newline="\n")
    print(f"Hotovo: {len(jedla)} jedál v HTML, JSON-LD, sitemap.xml")


if __name__ == "__main__":
    sys.exit(main())
