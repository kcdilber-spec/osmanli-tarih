"""CSV dosyasındaki tarih sütununu toplu çevirir.

Başlıkla aynı sayıda alanı olan satırlarda bütün sütunlar ve değerler
korunur; sona sonuç ve kaynak sütunları eklenir (``EK_SUTUNLAR``). Eklenen bir
sütun adı girdide zaten varsa iş reddedilir; ``onek`` (ör. ``"ot_"``) ile
eklenen adlara ön ek verilir. Yinelenen başlık reddedilir.

**Bozuk satırlar** (başlıktan fazla ya da eksik alan) çevrilmez ve silinmez:

- Ana çıktıda ``durum=gecersiz`` olur; satırın bütün ham alanları
  ``ham_alanlar`` sütununda JSON listesi olarak, alan sınırları ve eksik alan
  sayısı korunarak yazılır.
- ``reddedilen`` akışı verilirse satır ayrıca, alanları olduğu gibi,
  ``satir_no, neden, alan1, alan2, ...`` biçiminde oraya yazılır.

``tablo_guvenli=True`` elektronik tablo programları için güvenli çıktı verir:
``= + - @`` (tam genişlik biçimleri dahil) ya da sekme/satır başı/yeni satırla
başlayan hücrelerin başına ``'`` konur. Varsayılan ham çıktı veriyi değiştirmez.
"""
from __future__ import annotations

import csv
import json
from typing import IO, NamedTuple

from .sonuc import metinden_sonuc

EK_SUTUNLAR = ("miladi", "julyen", "gun_adi", "olasi_bas", "olasi_son", "durum", "model",
               "adaylar", "uyari", "hata", "rejim", "model_turu", "model_parametreleri",
               "aday_durumu", "adaylar_json", "kaynak", "tarih_turu", "belgesel_dogrulama",
               "paket_surumu", "ham_alanlar")
_FORMUL_BASLARI = ("=", "+", "-", "@", "\t", "\r", "\n",
                   "\uff1d", "\uff0b", "\uff0d", "\uff20")


class TopluOzet(NamedTuple):
    cevrilen: int    # durum: kural, aritmetik ya da model
    belirsiz: int    # durum: belirsiz, profil-disi ya da cozulemedi
    hatali: int      # durum: gecersiz ya da bozuk satır
    toplam: int
    reddedilen: int = 0   # bozuk yapılı satırlar (hatali içinde de sayılır)

    @property
    def temiz_mi(self) -> bool:
        return self.belirsiz == 0 and self.hatali == 0


def _guvenli(deger):
    if isinstance(deger, str) and deger.startswith(_FORMUL_BASLARI):
        return "'" + deger
    return deger


def csv_cevir(girdi: IO[str], cikti: IO[str], sutun: str, takvim: str,
              ayirici: str | None = None, *, onek: str = "", tablo_guvenli: bool = False,
              profil=None, reddedilen: IO[str] | None = None) -> TopluOzet:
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
    okuyucu = csv.reader(girdi, delimiter=ayirici)
    baslik = next(okuyucu, None)
    if baslik is None or sutun not in baslik:
        raise ValueError(f"'{sutun}' sütunu bulunamadı: {baslik}")
    yinelenen = sorted({a for a in baslik if baslik.count(a) > 1})
    if yinelenen:
        raise ValueError(f"Girdide yinelenen sütun adı var, veri kaybolabilir: {yinelenen}")
    ekler = [onek + a for a in EK_SUTUNLAR]
    cakisan = [a for a in ekler if a in baslik]
    if cakisan:
        raise ValueError(f"Eklenecek sütun adları girdide zaten var: {cakisan}; "
                         "ön ek verin (ör. onek='ot_' ya da --onek ot_)")
    g = _guvenli if tablo_guvenli else (lambda x: x)
    yazici = csv.writer(cikti, delimiter=ayirici, lineterminator="\n")
    yazici.writerow([g(a) for a in baslik + ekler])
    red_yazici = None
    if reddedilen is not None:
        red_yazici = csv.writer(reddedilen, delimiter=ayirici, lineterminator="\n")
        red_yazici.writerow(["satir_no", "neden", "ham_alanlar..."])
    kw = {"profil": profil} if takvim == "mali" else {}
    sira = baslik.index(sutun)
    cevrilen = belirsiz = hatali = toplam = red = 0
    for alanlar in okuyucu:
        if not alanlar:
            continue   # boş satır veri taşımaz
        toplam += 1
        if len(alanlar) != len(baslik):
            red += 1
            hatali += 1
            fark = len(alanlar) - len(baslik)
            neden = (f"Satırda {len(baslik)} alan beklenirken {len(alanlar)} alan var "
                     f"({'fazla' if fark > 0 else 'eksik'}: {abs(fark)}); çevrilmedi")
            ek = dict.fromkeys(EK_SUTUNLAR, "")
            ek.update(durum="gecersiz", hata=neden + "; ham alanlar 'ham_alanlar' sütununda",
                      ham_alanlar=json.dumps(alanlar, ensure_ascii=False))
            temel = (alanlar + [""] * len(baslik))[:len(baslik)]
            if red_yazici is not None:
                red_yazici.writerow([okuyucu.line_num, neden, *(g(a) for a in alanlar)])
        else:
            s = metinden_sonuc(alanlar[sira].strip(), takvim, **kw)
            ek = s.sozluk()
            ek["ham_alanlar"] = ""
            if s.durum == "gecersiz":
                hatali += 1
            elif s.durum in ("belirsiz", "profil-disi", "cozulemedi"):
                belirsiz += 1
            else:
                cevrilen += 1
            temel = alanlar
        yazici.writerow([g(v) for v in temel] + [g(ek[k]) for k in EK_SUTUNLAR])
    return TopluOzet(cevrilen, belirsiz, hatali, toplam, red)


__all__ = ["EK_SUTUNLAR", "TopluOzet", "csv_cevir"]
