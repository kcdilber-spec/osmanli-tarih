"""CSV dosyasındaki tarih sütununu toplu çevirir.

Girdi dosyasındaki tüm sütunlar korunur; sona ``miladi``, ``gun_adi``,
``olasi_bas``, ``olasi_son`` (yalnız Hicrî) ve ``hata`` sütunları eklenir.
Çevrilemeyen satırlar silinmez; ``hata`` sütununa nedeni yazılır.
"""
from __future__ import annotations

import csv
from datetime import timedelta
from typing import IO

from . import cevir
from .hatalar import GecersizTarih


def csv_cevir(girdi: IO[str], cikti: IO[str], sutun: str, takvim: str,
              ayirici: str | None = None) -> tuple[int, int]:
    """Satırları çevirir; (başarılı, hatalı) sayılarını döndürür."""
    ornek = girdi.read(4096)
    girdi.seek(0)
    if ayirici is None:
        try:
            ayirici = csv.Sniffer().sniff(ornek, delimiters=",;\t").delimiter
        except csv.Error:
            ayirici = ","
    okuyucu = csv.DictReader(girdi, delimiter=ayirici)
    if okuyucu.fieldnames is None or sutun not in okuyucu.fieldnames:
        raise ValueError(f"'{sutun}' sütunu bulunamadı: {okuyucu.fieldnames}")
    ekler = ["miladi", "gun_adi", "olasi_bas", "olasi_son", "hata"]
    yazici = csv.DictWriter(cikti, fieldnames=list(okuyucu.fieldnames) + ekler,
                            delimiter=ayirici, lineterminator="\n")
    yazici.writeheader()
    iyi = kotu = 0
    for satir in okuyucu:
        deger = (satir.get(sutun) or "").strip()
        sonuc = dict.fromkeys(ekler, "")
        try:
            t = cevir.metinden_cevir(deger, takvim)
            sonuc.update(miladi=t.isoformat(), gun_adi=cevir.gun_adi(t))
            if takvim == "hicri":
                sonuc.update(olasi_bas=(t - timedelta(days=2)).isoformat(),
                             olasi_son=(t + timedelta(days=2)).isoformat())
            iyi += 1
        except (GecersizTarih, ValueError) as h:
            sonuc["hata"] = str(h)
            kotu += 1
        yazici.writerow({**satir, **sonuc})
    return iyi, kotu

