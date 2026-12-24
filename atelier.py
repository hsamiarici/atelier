"""
atelier.py
----------
Atelier Paketi — Tek Noktadan Ana Başlatıcı Betik (Master Orchestrator CLI)

Tüm modülleri (atelier-core ses/görsel çekirdeği, gizli-defter şifreli günlüğü,
misra köprüsü ve sigil galerisi) tek bir çatı altında toplar.

Kullanım Örnekleri:
  python atelier.py core                  # Çekirdek WebSocket sunucusunu başlatır ve Hub'ı tarayıcıda açar
  python atelier.py core --simulate       # Mikrofonsuz test modunda çalıştırır
  python atelier.py core --calibrate      # Ortam gürültüsünü kalibre eder
  python atelier.py core --midi           # MIDI klavye desteğiyle çalıştırır
  python atelier.py defter galeri         # Gizli Defter sigil galerisini tarayıcıda sergiler
  python atelier.py defter add "not..."   # Şifreli deftere yeni giriş ekler
  python atelier.py defter list          # Defter girişlerini listeler
  python atelier.py tezhip --misra "..."  # Şiir motoru köprüsüyle Tezhip üretir
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT_DIR = Path(__file__).parent
CORE_DIR = ROOT_DIR / "atelier-core"
DEFTER_DIR = ROOT_DIR / "gizli-defter"
HUB_INDEX = CORE_DIR / "index.html"


def cmd_core(args):
    """atelier-core çekirdeğini çalıştırır ve isteğe bağlı olarak Hub'ı tarayıcıda açar."""
    main_py = CORE_DIR / "main.py"
    if not main_py.exists():
        print(f"Hata: {main_py} bulunamadı.")
        sys.exit(1)

    cmd = [sys.executable, str(main_py)]
    if args.simulate:
        cmd.append("--simulate")
    if args.calibrate:
        cmd.append("--calibrate")
    if args.midi:
        cmd.append("--midi")

    if not args.no_browser and HUB_INDEX.exists():
        url = f"file://{HUB_INDEX.resolve()}"
        print(f"[atelier] Atölye Hub açılıyor: {url}")
        webbrowser.open(url)

    print(f"[atelier] Çekirdek başlatılıyor: {' '.join(cmd)}")
    subprocess.run(cmd, cwd=CORE_DIR)


def cmd_defter(args):
    """gizli-defter komutlarını çalıştırır."""
    sigil_py = DEFTER_DIR / "sigil_defter.py"
    if not sigil_py.exists():
        print(f"Hata: {sigil_py} bulunamadı.")
        sys.exit(1)

    defter_args = args.defter_args
    if not defter_args:
        defter_args = ["list"]

    cmd = [sys.executable, str(sigil_py)] + defter_args
    subprocess.run(cmd, cwd=DEFTER_DIR)


def cmd_tezhip(args):
    """misra_koprusu.py çalıştırır."""
    kopru_py = CORE_DIR / "misra_koprusu.py"
    if not kopru_py.exists():
        print(f"Hata: {kopru_py} bulunamadı.")
        sys.exit(1)

    cmd = [sys.executable, str(kopru_py)]
    if args.misra:
        cmd.extend(["--misra", args.misra])
    if args.indir:
        cmd.append("--indir")

    subprocess.run(cmd, cwd=CORE_DIR)


def cmd_galeri(args):
    """Sigil galerisini üretir ve tarayıcıda açar."""
    sigil_py = DEFTER_DIR / "sigil_defter.py"
    cmd = [sys.executable, str(sigil_py), "galeri"]
    subprocess.run(cmd, cwd=DEFTER_DIR)


def main():
    parser = argparse.ArgumentParser(
        description="Atelier — Tek Noktadan Ana Başlatıcı (Master CLI)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="subcommand", help="Alt komutlar")

    # core
    p_core = sub.add_parser("core", help="atelier-core ses/görsel çekirdeğini ve Hub'ı başlat")
    p_core.add_argument("--simulate", action="store_true", help="Mikrofonsuz test modu")
    p_core.add_argument("--calibrate", action="store_true", help="Ortam dip gürültüsünü kalibre et")
    p_core.add_argument("--midi", action="store_true", help="MIDI klavye dinlemeyi aktif et")
    p_core.add_argument("--no-browser", action="store_true", help="Tarayıcıda Hub'ı otomatik açma")

    # defter
    p_defter = sub.add_parser("defter", help="Gizli Defter komutlarını çalıştır (add, list, galeri, read, init)")
    p_defter.add_argument("defter_args", nargs=argparse.REMAINDER, help="sigil_defter.py argümanları")

    # tezhip
    p_tezhip = sub.add_parser("tezhip", help="Mısradan Tezhip ürettir ve tarayıcıda aç")
    p_tezhip.add_argument("--misra", help="Mısra metni")
    p_tezhip.add_argument("--indir", action="store_true", help="Otomatik SVG indir")

    # galeri
    sub.add_parser("galeri", help="Gizli Defter sigil galerisini doğrudan aç")

    args = parser.parse_args()

    if args.subcommand == "core":
        cmd_core(args)
    elif args.subcommand == "defter":
        cmd_defter(args)
    elif args.subcommand == "tezhip":
        cmd_tezhip(args)
    elif args.subcommand == "galeri":
        cmd_galeri(args)
    else:
        # Varsayılan: parametresiz çalıştırılırsa core başlat
        parser.print_help()


if __name__ == "__main__":
    main()
