# Phong Nam – menu po slovensky

Neoficiálny slovenský preklad menu vietnamského bistra Phong Nam (trhovisko Miletičova, Bratislava). Menu je spracované z 9 fotiek, ktoré boli odfotené 16. 11. 2026 na stene bistra.

- **Web:** https://michalbobus.github.io/phong-nam-menu/ (priečinok [docs/](docs/), GitHub Pages). Obsahuje karty jedál s obrázkami, tabuľku, filtre a slovníček.
- **Dokument:** [export/phong_nam_menu.pdf](export/phong_nam_menu.pdf) a [export/phong_nam_menu.docx](export/phong_nam_menu.docx).
- **Údaje:** [data/menu.json](data/menu.json) je jediný zdroj pravdy pre web aj Word.

Postup spracovania a skripty sú opísané v [DOKUMENTACIA.md](DOKUMENTACIA.md).

## Štruktúra

```
data/menu.json          zdroj: 46 jedál + súradnice výrezov z fotiek
tools/orez_fotiek.py    vyreže obrázky jedál → docs/img/, skopíruje údaje → docs/menu.json
tools/vytvor_seo.py     predvykreslí menu do HTML, JSON-LD a sitemap pre vyhľadávače
tools/vytvor_docx.py    vytvorí export/phong_nam_menu.docx z data/menu.json
docs/                   statický web (index.html, menu.json, img/)
export/                 PDF (export z dokumentu v Claude) a Word
fotky menu/             pôvodné fotky (nie sú v repozitári, pozri .gitignore)
```

## Rýchle príkazy

```
python tools/orez_fotiek.py      # po zmene data/menu.json
python tools/vytvor_seo.py       # potom: menu do HTML pre vyhľadávače
python tools/vytvor_docx.py      # nový Word
cd docs && python -m http.server 8931 --bind 127.0.0.1   # náhľad webu
```

Stránku neprevádzkuje bistro Phong Nam. Platia ceny na stene podniku.
