"""
misra_koprusu.py
-----------------
hece_kafiye.py (veya adı her neyse, senin şiir üretim motorun) ile
tezhip.html arasında köprü. Üretilen mısrayı alır, tarayıcıda
tezhip.html'i o mısrayla otomatik doldurup açar.

BEKLENEN ARAYUZ (interface sozlesmesi):
  Bu betik, calisma dizininde/PYTHONPATH'te bir 'hece_kafiye' modulu
  arar ve asagidaki fonksiyon adlarindan ILK BULUNANI cagirir:
    - uret_misra() -> str
    - generate_line() -> str
    - uret() -> str

  SENIN GERCEK MOTORUNUN ARAYUZU BUNLARDAN FARKLIYSA:
  asagidaki ADAY_FONKSIYONLAR listesine kendi fonksiyon adini ekle,
  ya da hece_kafiye_ile_uret() fonksiyonunu dogrudan kendi cagrina
  gore duzenle -- tek satirlik bir degisiklik.

  Hicbir fonksiyon bulunamazsa (hece_kafiye.py bu dizinde degilse
  ya da arayuz uyusmuyorsa) yerlesik bir DEMO uretici devreye girer.
  Bu sadece koprunun kendisini test etmek icin -- gercek motorunun
  yerini tutmasi beklenmiyor.

KULLANIM:
  python misra_koprusu.py                    # uret, tarayicida ac
  python misra_koprusu.py --indir             # ayrica SVG'yi otomatik indir
  python misra_koprusu.py --misra "kendi mısran"   # ureticiyi atla, dogrudan kullan
"""

from __future__ import annotations

import argparse
import importlib
import random
import sys
import webbrowser
from pathlib import Path
from urllib.parse import quote

TEZHIP_HTML = Path(__file__).parent / "tezhip.html"

# Senin gercek motorunun disa actigi fonksiyon adi bunlardan farkliysa
# buraya ekle (ilk eslesen kullanilir).
ADAY_FONKSIYONLAR = ("uret_misra", "generate_line", "uret")

DEMO_MISRALAR = [
    "sükût uzadıkça derinleşir",
    "her nefes bir daha gelmeyecek",
    "aynadaki yüz bana mı benziyor",
    "gece yarısı makamlar konuşur",
    "elin değince desen doğar",
]


def hece_kafiye_ile_uret() -> str | None:
    """hece_kafiye modulunu bulmaya calisir, bulursa taniyabildigi ilk
    fonksiyonu cagirir. Bulamazsa/basarisiz olursa None doner -- hata
    firlatmaz, cagiran taraf demo'ya duser."""
    try:
        mod = importlib.import_module("hece_kafiye")
    except ImportError:
        return None

    for fn_name in ADAY_FONKSIYONLAR:
        fn = getattr(mod, fn_name, None)
        if callable(fn):
            try:
                result = fn()
            except Exception as e:
                print(f"[uyari] hece_kafiye.{fn_name}() cagrisi basarisiz: {e}", file=sys.stderr)
                continue
            if isinstance(result, str) and result.strip():
                return result.strip()
    return None


def demo_misra_uret() -> str:
    return random.choice(DEMO_MISRALAR)


def main() -> None:
    parser = argparse.ArgumentParser(description="hece_kafiye.py -> tezhip.html koprusu")
    parser.add_argument("--misra", help="dogrudan misra ver, uretici atlanir")
    parser.add_argument("--indir", action="store_true", help="SVG'yi otomatik indir")
    args = parser.parse_args()

    if args.misra:
        misra, kaynak = args.misra, "elle girildi"
    else:
        misra = hece_kafiye_ile_uret()
        if misra:
            kaynak = "hece_kafiye.py"
        else:
            misra, kaynak = demo_misra_uret(), "demo (hece_kafiye.py bulunamadi/arayuz uyusmadi)"

    print(f"Mısra ({kaynak}): {misra}")

    if not TEZHIP_HTML.exists():
        print(f"Hata: {TEZHIP_HTML} bulunamadı. Bu betik tezhip.html ile aynı klasörde olmalı.")
        sys.exit(1)

    url = f"file://{TEZHIP_HTML.resolve()}?misra={quote(misra)}"
    if args.indir:
        url += "&otoIndir=1"

    print(f"Açılıyor: {url}")
    webbrowser.open(url)


if __name__ == "__main__":
    main()
