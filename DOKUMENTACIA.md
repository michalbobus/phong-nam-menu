# Technická dokumentácia

## 1. Vstup

V priečinku `fotky menu/` je 9 fotiek z telefónu (4096×3072, JPEG) zo 16. 11. 2026. Sú na nich plagáty jedál na stene a na dverách bistra. Pri každom plagáte je ručne písaný vietnamský názov, číslo jedla (Č.) a cena na bielej cenovke v tvare hviezdy.

Pôvodné fotky nie sú v repozitári, lebo v odrazoch skla sú zachytení ľudia. Repozitár je verejný kvôli GitHub Pages.

## 2. OCR a preklad

Text z fotiek neprečítal OCR nástroj. Prečítal ho Claude (Opus 5.5) priamo z obrázkov. Klasické OCR by si s ručným písmom na pokrčených plagátoch a vietnamskou diakritikou poradilo zle. Pravidlá:

- **Cena:** platí biela cenovka. Staršie ceny písané fixkou priamo na fotke sú často prečiarknuté a ignorujú sa.
- **Číslo:** z cenovky (Č. 38). Ak chýba, použije sa ručný nápis na plagáte. Dve jedlá nemajú číslo (Bánh xèo, Salát tôm).
- **Neistota:** čo sa nedalo spoľahlivo prečítať, má v názve alebo cene otáznik (?) a vysvetlenie v stĺpci Poznámka. Týka sa to jedál č. 04, 79, 81, 85, 86, 8?, 87, 89, 129, 131, 133, 139, 150 a krevetového šalátu Salát tôm.
- **Preklad:** názvy sú preložené zo slov vietnamského názvu (bò = hovädzie, xào = restované…). Popis vychádza z toho, čo je vidieť na fotke, a z bežného zloženia daného vietnamského jedla.
- **Overenie:** Instagram podniku (@phongnambistro) potvrdil niektoré detaily: lá lốt je mleté hovädzie a bravčové v listoch, kačica sa grilovala na drevenom uhlí a podnik má sklené rezance. Otváracie hodiny sú z bia profilu. Telefón je z Facebooku, platba v hotovosti z recenzií.

### Odhadované stĺpce

| Stĺpec | Ako sa určil |
| --- | --- |
| Mäso | z názvu (bò, gà, vịt…), inak z fotky |
| Palivosť 0–3 | 0 = nepálivé; 1 = viditeľné čili alebo červený vývar. Vietnamská kuchyňa nechá pálivosť na hosťovi (sriracha a čili na pulte). |
| Porcia S/M/L/XL | z ceny a veľkosti taniera na fotke: S = predjedlo, M 9–11 €, L 12–14 €, XL od 15 € |
| Typ | polievka, bún (rezance), wok (restované s ryžou), šalát, bánh cuốn (ryžové rolky), predjedlo; slúži na filtre na webe |

## 3. Dokument v Claude

Prvá verzia vznikla ako dokument v aplikácii Claude (Claude Docs). Dá sa otvoriť aj v telefóne a obsahuje úvod, tabuľku a tipy na objednávanie. `export/phong_nam_menu.pdf` je jeho export do PDF (A4).

Word (`export/phong_nam_menu.docx`) generuje skript `tools/vytvor_docx.py` z `data/menu.json` s rovnakým textom. Tabuľka je na šírku A4 a hlavička sa opakuje na každej strane. Export dokumentu do Wordu sa nedal uložiť priamo, preto sa generuje lokálne.

## 4. Údaje – `data/menu.json`

```json
{"c": "90", "orig": "Bún bò Nam Bộ", "sk": "Južanské rezance s hovädzím",
 "popis": "…", "cena": 12, "cena_neista": false, "maso": "hovädzie",
 "palivost": "0", "porcia": "L", "typ": "bun", "pozn": "…",
 "poradie": 86.5,
 "foto": ["IMG_20261116_110702.jpg", 1035, 690, 1360, 1010]}
```

- `foto` = súbor a obdĺžnik x0, y0, x1, y1 v súradniciach **zmenšenej** fotky (dlhšia strana 2000 px). Skript ich prepočíta na plné rozlíšenie.
- `poradie` je nepovinné. Určuje poradie pri triedení podľa čísla, ak číslo nie je celé (8? → za č. 86).
- `cena_neista` pridá k cene „(?)“.

## 5. Obrázky jedál – `tools/orez_fotiek.py`

1. Pre každé jedlo vyreže z fotky obdĺžnik `foto` (po otočení podľa EXIF).
2. Výrez upraví na 640×480 (4:3, `ImageOps.fit`, stred).
3. Fotky vyblednutých plagátov vylepší cez `autocontrast(cutoff=1)` a sýtosť farieb ×1,15.
4. Uloží `docs/img/<číslo>-<poradie>.jpg` (JPEG q82, progresívny, približne 40–70 kB).
5. Do `docs/menu.json` zapíše údaje doplnené o pole `obrazok`.

Súradnice výrezov boli odhadnuté ručne z náhľadov a overené na kontaktnom hárku všetkých 46 výrezov.

## 6. Web – `docs/`

Je to jeden statický súbor `index.html` bez buildu a bez knižníc, ktorý načíta `menu.json`.

- **Dizajn** je inšpirovaný webom kytyps5.github.io: úzke veľké nadpisy (Big Shoulders Display 800, verzálky), text Public Sans, svetlé pozadie, karty s fotkami, pruhový graf „v skratke“ a tmavý režim.
- **Farby** sú inšpirované logom bistra (žltý kruh, oranžovočervený stred): `#C2412D` a `#F2B705` na krémovom `#FBF6EC`. Logo podniku sa na webe nepoužíva, je tam len neutrálny kruh s iniciálami PN.
- **Funkcie:** vyhľadávanie bez ohľadu na diakritiku, filtre (typ, mäso, porcia), triedenie podľa čísla alebo ceny, prepínanie medzi kartami a tabuľkou, slovníček a tipy, ktoré po kliknutí vyfiltrujú jedlo.
- **Mobil:** jeden stĺpec, filtre sa posúvajú vodorovne, panel filtrov sa nelepí k hornej hrane.
- **Diakritika:** pri vietnamských verzálkach (BÚN, CUỐN) treba riadkovanie aspoň 1,08, inak sa znamienka prekrývajú s riadkom nad nimi.

Lokálny náhľad: `cd docs && python -m http.server 8931 --bind 127.0.0.1` (port 8765 je obsadený iným projektom).

### Vyhľadávače (SEO) – `tools/vytvor_seo.py`

Cieľ: aby web našiel Google, Bing aj Seznam pri hľadaní „phong nam menu“, „phong nam miletičova“ a podobne.

- **Hlavička** `index.html`: titulok a popis s kľúčovými slovami (Phong Nam, menu, Miletičova, Bratislava, vietnamské), `canonical`, Open Graph s absolútnou adresou obrázka, `robots: index, follow`.
- **Predvykreslené menu:** skript vloží karty všetkých jedál priamo do HTML medzi `<!--JEDLA-->` a `<!--/JEDLA-->`. Vyhľadávač tak vidí celé menu aj bez JavaScriptu. JavaScript ich po načítaní `menu.json` prekreslí rovnakým kódom. Ak sa zmení vzhľad karty v JS (`karta()`), treba rovnako upraviť `karta()` v skripte.
- **Štruktúrované dáta** schema.org (`WebPage` + `Restaurant` + `Menu` s `MenuSection`/`MenuItem` a cenami) medzi `<!--JSONLD-->` a `<!--/JSONLD-->`. Stránka je v nich označená ako stránka *o* bistre, nie ako stránka bistra.
- **`docs/sitemap.xml`** s adresou stránky a obrázkami jedál. `robots.txt` v podpriečinku `github.io/phong-nam-menu/` vyhľadávače ignorujú (musí byť v koreni domény), preto sa sitemap odosiela ručne.
- **Po prvom zverejnení:** pridať web do [Google Search Console](https://search.google.com/search-console) (vlastníctvo typu *predpona adresy URL*, overenie súborom HTML do `docs/`), odoslať `sitemap.xml` a požiadať o indexovanie. To isté v [Bing Webmaster Tools](https://www.bing.com/webmasters) (dá sa importovať z Google). Seznam: [search.seznam.cz/pridat-stranku](https://search.seznam.cz/pridat-stranku).
- **Odkazy zvonka** pomáhajú najviac: zdieľanie na Facebooku, Reddite (r/Bratislava), v recenzii na Google Mapách a pod.

Kontrola: [Rich Results Test](https://search.google.com/test/rich-results) a [validator.schema.org](https://validator.schema.org/).

## 7. Publikovanie

GitHub Pages z vetvy `main`, priečinok `/docs`. Súbor `docs/.nojekyll` vypne spracovanie cez Jekyll.

## 8. Zmena menu

1. Uprav `data/menu.json`. Pri novom jedle pridaj aj `foto` so súradnicami.
2. `python tools/orez_fotiek.py`, `python tools/vytvor_seo.py` a `python tools/vytvor_docx.py`.
3. Aktualizuj dokument v Claude a znova exportuj PDF.
4. Commit a push na `main`.
