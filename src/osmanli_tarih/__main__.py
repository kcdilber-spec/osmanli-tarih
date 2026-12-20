"""Komut satırı: python -m osmanli_tarih hicri "12 Rebîülevvel 1300" """
from __future__ import annotations

import argparse
import sys
from datetime import date

from . import cevir
from .hatalar import GecersizTarih


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="osmanli-tarih",
                                description="Osmanlı dönemi tarihlerini çevirir.")
    p.add_argument("takvim", choices=["hicri", "rumi", "miladi"])
    p.add_argument("tarih", help='"12 Rebîülevvel 1300", "15 Şubat 1332" ya da "1917-03-01"')
    p.add_argument("--gun", help="Belgede yazan haftanın günü (yalnız hicri için), ör. Cuma")
    a = p.parse_args(argv)
    try:
        if a.takvim == "miladi":
            t = date.fromisoformat(a.tarih)
            print(f"Miladî: {t.isoformat()} ({cevir.gun_adi(t)})")
            print(f"Hicrî : {cevir.miladi_to_hicri(t)} (aritmetik, ±1-2 gün)")
            try:
                print(f"Rumî  : {cevir.miladi_to_rumi(t)}")
            except GecersizTarih:
                print("Rumî  : (1840-1925 aralığı dışında)")
            return 0
        t = cevir.metinden_cevir(a.tarih, a.takvim)
        print(f"Miladî: {t.isoformat()} ({cevir.gun_adi(t)})")
        if a.takvim == "hicri":
            gun, ay, yil = cevir.adlar.coz(a.tarih)
            bas, son = cevir.olasi_aralik(yil, ay, gun)
            print(f"Olası aralık: {bas.isoformat()} - {son.isoformat()}")
            if a.gun:
                adaylar = cevir.hafta_gunuyle_esle(yil, ay, gun, a.gun)
                print("Güne uyan: " + (", ".join(x.isoformat() for x in adaylar) or "yok"))
        return 0
    except (GecersizTarih, ValueError) as h:
        print(f"Hata: {h}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
