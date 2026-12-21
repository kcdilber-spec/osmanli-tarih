"""CSV dosyasındaki tarih sütununu toplu çevirir.

Girdi dosyasındaki tüm sütunlar ve değerler korunur; sona sonuç sütunları
eklenir (``EK_SUTUNLAR``). Eklenen bir sütun adı girdide zaten varsa iş
reddedilir; ``onek`` (ör. ``"ot_"``) ile eklenen adlara ön ek verilir.

Hiçbir satır silinmez. Başlıktan fazla alanı olan satır çevrilmez; fazla
alanlar ``hata`` sütununa yazılır ve iş sürer.

``tablo_guvenli=True`` elektronik tablo programları için güvenli çıktı verir:
``= + - @`` ya da sekme/satır başıyla başlayan hücrelerin başına ``'`` konur,
böylece formül olarak yorumlanmazlar. Varsayılan ham çıktı veriyi değiştirmez.
"""
from __future__ import annotations

import csv
from typing import IO, NamedTuple

from .sonuc import metinden_sonuc

EK_SUTUNLAR = ("miladi", "julyen", "gun_adi", "olasi_bas", "olasi_son", "durum", "model",
               "adaylar", "uyari", "hata")
_FORMUL_BASLARI = ("=", "+", "-", "@", "\t", "\r")


class TopluOzet(NamedTuple):
    cevrilen: int    # durum: kural, aritmetik ya da model
    belirsiz: int    # durum: belirsiz ya da profil-disi
    hatali: int      # durum: gecersiz, ya da bozuk satır
    toplam: int


def _guvenli(deger):
    if isinstance(deger, str) and deger.startswith(_FORMUL_BASLARI):
        return "'" + deger
    return deger


def csv_cevir(girdi: IO[str], cikti: IO[str], sutun: str, takvim: str,
              ayirici: str | None = None, *, onek: str = "", tablo_guvenli: bool = False,
              profil=None) -> TopluOzet:
    """Satırları çevirir; ``TopluOzet`` döndürür."""
    if takvim not in ("hicri", "rumi", "mali"):
        raise ValueError("takvim 'hicri', 'rumi' ya da 'mali' olmalı")
    ornek = girdi.read(4096)
    girdi.seek(0)
    if ayirici is None:
        try:
            ayirici = csv.Sniffer().sniff(ornek, delimiters=",;\t").delimiter
        except csv.Error:
            ayirici = ","
    okuyucu = csv.DictReader(girdi, delimiter=ayirici)
    alanlar = okuyucu.fieldnames
    if alanlar is None or sutun not in alanlar:
        raise ValueError(f"'{sutun}' sütunu bulunamadı: {alanlar}")
    yinelenen = sorted({a for a in alanlar if alanlar.count(a) > 1})
    if yinelenen:
        raise ValueError(f"Girdide yinelenen sütun adı var, veri kaybolabilir: {yinelenen}")
    ekler = [onek + a for a in EK_SUTUNLAR]
    cakisan = [a for a in ekler if a in alanlar]
    if cakisan:
        raise ValueError(f"Eklenecek sütun adları girdide zaten var: {cakisan}; "
                         "ön ek verin (ör. onek='ot_' ya da --onek ot_)")
    yazici = csv.DictWriter(cikti, fieldnames=list(alanlar) + ekler, delimiter=ayirici,
                            lineterminator="\n")
    yazici.writerow({a: (_guvenli(a) if tablo_guvenli else a) for a in yazici.fieldnames})
    cevrilen = belirsiz = hatali = toplam = 0
    kw = {"profil": profil} if takvim == "mali" else {}
    for satir in okuyucu:
        toplam += 1
        fazla = satir.pop(None, None)
        if fazla is not None:
            ek = dict.fromkeys(EK_SUTUNLAR, "")
            ek["durum"] = "gecersiz"
            ek["hata"] = (f"Satırda başlıktan {len(fazla)} fazla alan var; çevrilmedi. "
                          f"Fazla alanlar: {' | '.join(fazla)}")
            hatali += 1
        else:
            deger = (satir.get(sutun) or "").strip()
            s = metinden_sonuc(deger, takvim, **kw)
            ek = s.sozluk()
            if s.durum == "gecersiz":
                hatali += 1
            elif s.durum in ("belirsiz", "profil-disi"):
                belirsiz += 1
            else:
                cevrilen += 1
        cikis = {k: ("" if v is None else v) for k, v in satir.items()}
        cikis.update({onek + k: v for k, v in ek.items()})
        if tablo_guvenli:
            cikis = {k: _guvenli(v) for k, v in cikis.items()}
        yazici.writerow(cikis)
    return TopluOzet(cevrilen, belirsiz, hatali, toplam)


__all__ = ["EK_SUTUNLAR", "TopluOzet", "csv_cevir"]
