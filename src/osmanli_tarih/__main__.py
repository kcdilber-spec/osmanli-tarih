"""Komut satırı.

  osmanli-tarih hicri "12 Rebîülevvel 1300" --gun Cuma
  osmanli-tarih hicri 29/Za/1306
  osmanli-tarih rumi "15 Şubat 1332"
  osmanli-tarih mali "1 Mart 1200"
  osmanli-tarih miladi 1917-03-01
  osmanli-tarih bul belge.txt
  osmanli-tarih toplu katalog.csv --sutun tarih --takvim hicri -o sonuc.csv
  osmanli-tarih tablo --bas 1200 --son 1342 -o muharrem.csv
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from . import adlar, bul, cevir, mali, tablo, toplu
from .hatalar import GecersizTarih


def _tek(takvim: str, metin: str, gun_adi: str | None) -> None:
    if takvim == "miladi":
        t = date.fromisoformat(metin)
        print(f"Miladî: {t.isoformat()} ({cevir.gun_adi(t)})")
        print(f"Hicrî : {cevir.miladi_to_hicri(t)} (aritmetik, ±1-2 gün)")
        try:
            print(f"Rumî  : {cevir.miladi_to_rumi(t)}")
        except GecersizTarih:
            print("Rumî  : (1840-1925 aralığı dışında)")
        return
    t = cevir.metinden_cevir(metin, takvim)
    print(f"Miladî: {t.isoformat()} ({cevir.gun_adi(t)})")
    if takvim == "mali":
        uyari = mali.uyari(adlar.coz(metin)[2])
        if uyari:
            print(f"Uyarı: {uyari}")
    if takvim == "hicri":
        gun, ay, yil = adlar.coz(metin)
        bas, son = cevir.olasi_aralik(yil, ay, gun)
        print(f"Olası aralık: {bas.isoformat()} - {son.isoformat()}")
        if gun_adi:
            adaylar = cevir.hafta_gunuyle_esle(yil, ay, gun, gun_adi)
            print("Güne uyan: " + (", ".join(x.isoformat() for x in adaylar) or "yok"))


def _cikti(yol: str | None):
    return open(yol, "w", encoding="utf-8", newline="") if yol else sys.stdout


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="osmanli-tarih",
                                description="Osmanlı dönemi tarihlerini çevirir.")
    alt = p.add_subparsers(dest="komut", required=True)
    for ad in ("hicri", "rumi", "mali", "miladi"):
        a = alt.add_parser(ad, help=f"Tek bir {ad} tarihi çevir")
        a.add_argument("tarih")
        if ad == "hicri":
            a.add_argument("--gun", help="Belgede yazan haftanın günü, ör. Cuma")
    b = alt.add_parser("bul", help="Metin dosyasındaki tarih ifadelerini bul ve çevir")
    b.add_argument("dosya", help="UTF-8 metin dosyası; '-' standart girdi")
    t = alt.add_parser("toplu", help="CSV dosyasındaki tarih sütununu çevir")
    t.add_argument("dosya")
    t.add_argument("--sutun", required=True)
    t.add_argument("--takvim", choices=["hicri", "rumi", "mali"], required=True)
    t.add_argument("-o", "--cikti")
    m = alt.add_parser("tablo", help="Her Hicrî yılın 1 Muharrem tablosu (kılavuzla karşılaştırma)")
    m.add_argument("--bas", type=int, default=1)
    m.add_argument("--son", type=int, default=1400)
    m.add_argument("-o", "--cikti")
    a = p.parse_args(argv)
    try:
        if a.komut in ("hicri", "rumi", "mali", "miladi"):
            _tek(a.komut, a.tarih, getattr(a, "gun", None))
        elif a.komut == "bul":
            metin = sys.stdin.read() if a.dosya == "-" else Path(a.dosya).read_text(encoding="utf-8")
            for f in bul.tarihleri_bul(metin):
                sonuc = f.miladi.isoformat() if f.miladi else f"HATA: {f.hata}"
                print(f"{f.metin}\t{f.takvim}\t{sonuc}")
        elif a.komut == "toplu":
            with open(a.dosya, encoding="utf-8-sig", newline="") as g, _cikti(a.cikti) as c:
                iyi, kotu = toplu.csv_cevir(g, c, a.sutun, a.takvim)
            print(f"{iyi} satır çevrildi, {kotu} satırda hata var.", file=sys.stderr)
        elif a.komut == "tablo":
            with _cikti(a.cikti) as c:
                tablo.muharrem_tablosu(c, a.bas, a.son)
        return 0
    except (GecersizTarih, ValueError, OSError) as h:
        print(f"Hata: {h}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
