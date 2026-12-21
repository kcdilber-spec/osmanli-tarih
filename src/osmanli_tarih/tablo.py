"""Kaynak kılavuzlarla karşılaştırma için yıl başı tablosu.

Unat'ın kılavuzu gibi eserler her Hicrî yılın 1 Muharrem'ini Miladî tarih ve
haftanın günüyle verir. Bu tablo aynı biçimde üretilir; kılavuzla satır satır
karşılaştırılarak paketin doğruluğu denetlenebilir.
"""
from __future__ import annotations

import csv
from typing import IO

from . import cevir
from ._jdn import jdn_to_julian
from .hicri import SON_YIL, artik_yil_mi, hicri_to_jdn


def muharrem_tablosu(cikti: IO[str], bas: int = 1, son: int = 1400) -> int:
    for ad, deger in (("bas", bas), ("son", son)):
        if isinstance(deger, bool) or not isinstance(deger, int):
            raise ValueError(f"{ad} tamsayı olmalı: {deger!r}")
    if not 1 <= bas <= son <= SON_YIL:
        raise ValueError(f"Yıl aralığı 1 <= bas <= son <= {SON_YIL} olmalı: {bas}-{son}")
    yazici = csv.writer(cikti, lineterminator="\n")
    # "miladi" sütunu öncül (proleptik) Gregoryen, "julyen" sütunu Jülyen tarihtir
    yazici.writerow(["hicri_yil", "miladi", "julyen", "gun_adi", "artik_yil"])
    for yil in range(bas, son + 1):
        t = cevir.hicri_to_miladi(yil, 1, 1)
        jy, jm, jd = jdn_to_julian(hicri_to_jdn(yil, 1, 1))
        yazici.writerow([yil, t.isoformat(), f"{jy:04d}-{jm:02d}-{jd:02d}",
                         cevir.gun_adi(t), "evet" if artik_yil_mi(yil) else "hayır"])
    return son - bas + 1
