"""Vyreze ilustracne obrazky jedal z fotiek menu podla suradnic v data/menu.json.

Suradnice su v pixeloch zmensenej verzie fotky (dlhsia strana 2000 px),
skript ich prepocita na povodne rozlisenie. Vystup: docs/img/<c>.jpg (640 px).
Pouzitie: python tools/orez_fotiek.py
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

KOREN = Path(__file__).resolve().parent.parent
FOTKY = KOREN / "fotky menu"
VYSTUP = KOREN / "docs" / "img"
STRANA = 640


def nazov_suboru(jedlo, poradie):
    c = re.sub(r"[^0-9a-z]", "", jedlo["c"].lower())
    return f"{c or 'x'}-{poradie:02d}.jpg"


def main():
    data = json.loads((KOREN / "data" / "menu.json").read_text(encoding="utf-8"))
    VYSTUP.mkdir(parents=True, exist_ok=True)
    cache = {}
    for i, jedlo in enumerate(data["jedla"]):
        subor, x0, y0, x1, y1 = jedlo["foto"]
        if subor not in cache:
            img = ImageOps.exif_transpose(Image.open(FOTKY / subor)).convert("RGB")
            cache[subor] = (img, max(img.size) / 2000)
        img, k = cache[subor]
        orez = img.crop((round(x0 * k), round(y0 * k), round(x1 * k), round(y1 * k)))
        # vystredit na stvorec 4:3
        orez = ImageOps.fit(orez, (STRANA, STRANA * 3 // 4), Image.LANCZOS)
        # fotky z vybledntych plagatov: vratit kontrast a farby
        orez = ImageOps.autocontrast(orez, cutoff=1)
        orez = ImageEnhance.Color(orez).enhance(1.15)
        meno = nazov_suboru(jedlo, i)
        orez.save(VYSTUP / meno, "JPEG", quality=82, optimize=True, progressive=True)
        jedlo["obrazok"] = f"img/{meno}"
    (KOREN / "docs" / "menu.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Hotovo: {len(data['jedla'])} obrazkov v {VYSTUP}")


if __name__ == "__main__":
    sys.exit(main())
