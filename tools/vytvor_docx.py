"""Vytvori Word verziu menu (export/phong_nam_menu.docx) z data/menu.json.

Obsah zodpoveda dokumentu v Claude (uvod, tabulka, tipy); tabulka je na
sirku A4, aby sa zmestilo 9 stlpcov.
Pouzitie: python tools/vytvor_docx.py
"""
import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

KOREN = Path(__file__).resolve().parent.parent

UVOD = [
    "Všetky jedlá sú z fotiek na stene bistra (16. 11. 2026); číslo Č. treba povedať pri objednávke. "
    "Ceny sú z bielych cenoviek, staršie prečiarknuté ceny na fotkách neplatia.",
]
LEGENDA = [
    "Palivosť: 0 = nepálivé, 1 = jemne (čili si pridáš sám), 2 = stredne, 3 = pálivé.",
    "Porcia: S = predjedlo, M = normálny obed (9–11 €), L = veľká misa (12–14 €), "
    "XL = obrovský tanier, pre veľmi hladného alebo na delenie (15 € a viac).",
    "Odhad porcie vychádza z ceny a z fotky, nie z gramáže (tá na menu nie je).",
    "Otáznik (?) znamená, že názov alebo cena sa na fotke nedali spoľahlivo prečítať.",
]
TIPY = [
    "Slovníček: phở = polievka s plochými rezancami, bún = tenké ryžové rezance, cơm = ryža, "
    "xào = restované, nướng = grilované, trộn = miešané (šalát, bez vývaru), bò = hovädzie, "
    "gà = kuracie, vịt/ngan = kačica, tôm = krevety, cá = ryba, đậu phụ = tofu.",
    "Veľký hlad: č. 195, 150, 199 alebo restované hovädzie s ryžou (č. 11, 77, 132, 152, 168).",
    "Rozumný obed do 12 €: č. 38 alebo 39 (phở), č. 90, 91, 84.",
    "Bez mäsa: č. 15, 133, 135; rybaciu omáčku treba pri objednávke vylúčiť.",
    "Palivosť si doladíš sriracha a čili pastou na pulte; väčšina jedál príde nepálivá.",
    "Overiť pri pulte: č. 79, 81, 131 (bez názvu), cenu č. 86 a šalátu Salát tôm a číslo kreviet na sladkokyslo (8?).",
]
STLPCE = ["Č.", "Pôvodný názov", "Preklad", "Popis", "Cena", "Mäso", "Palivosť", "Porcia", "Poznámka"]
SIRKY = [1.0, 3.2, 3.6, 7.0, 1.6, 2.4, 1.5, 1.4, 4.0]


def cena(j):
    t = f"{j['cena']:g}".replace(".", ",") + " €"
    return t + " (?)" if j.get("cena_neista") else t


def tienovanie(bunka, farba):
    tc = bunka._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), farba)
    tc.append(shd)


def main():
    data = json.loads((KOREN / "data" / "menu.json").read_text(encoding="utf-8"))
    doc = Document()
    styl = doc.styles["Normal"]
    styl.font.name = "Calibri"
    styl.font.size = Pt(10)

    sek = doc.sections[0]
    sek.orientation = WD_ORIENT.LANDSCAPE
    sek.page_width, sek.page_height = Cm(29.7), Cm(21.0)
    for okraj in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sek, okraj, Cm(1.5))

    doc.add_heading(data["nazov"], level=0)
    p = data["podnik"]
    doc.add_paragraph(f"{p['adresa']} · {p['hodiny']} · tel. {p['telefon']}")

    doc.add_heading("Ako čítať tabuľku", level=1)
    for t in UVOD:
        doc.add_paragraph(t)
    for t in LEGENDA:
        doc.add_paragraph(t, style="List Bullet")

    doc.add_heading("Jedlá podľa čísla", level=1)
    jedla = data["jedla"]
    tab = doc.add_table(rows=1, cols=len(STLPCE))
    tab.style = "Table Grid"
    for i, nazov in enumerate(STLPCE):
        b = tab.rows[0].cells[i]
        b.text = ""
        r = b.paragraphs[0].add_run(nazov)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        tienovanie(b, "C2412D")
    for n, j in enumerate(jedla):
        riadok = tab.add_row().cells
        hodnoty = [j["c"], j["orig"], j["sk"], j["popis"], cena(j), j["maso"],
                   j["palivost"], j["porcia"], j["pozn"]]
        for i, h in enumerate(hodnoty):
            riadok[i].text = h
            for par in riadok[i].paragraphs:
                for r in par.runs:
                    r.font.size = Pt(8.5)
            if n % 2:
                tienovanie(riadok[i], "FBF3E4")
    for riadok in tab.rows:
        for i, s in enumerate(SIRKY):
            riadok.cells[i].width = Cm(s)
    # hlavicka tabulky sa opakuje na kazdej strane
    trpr = tab.rows[0]._tr.get_or_add_trPr()
    hl = OxmlElement("w:tblHeader")
    hl.set(qn("w:val"), "true")
    trpr.append(hl)

    doc.add_heading("Tipy na objednávanie", level=1)
    for t in TIPY:
        doc.add_paragraph(t, style="List Bullet")

    vystup = KOREN / "export" / "phong_nam_menu.docx"
    vystup.parent.mkdir(exist_ok=True)
    doc.save(vystup)
    print(f"Hotovo: {vystup} ({len(jedla)} jedál)")


if __name__ == "__main__":
    main()
