"""Kullanıcıya yönelik çeviri işlevleri.

Miladî tarihler ``datetime.date`` olarak döner. 15 Ekim 1582 öncesi için bu
**öncül (proleptik) Gregoryen** tarihtir; Jülyen karşılık ``Sonuc.julyen`` ve
``Sonuc.gosterim`` ile ya da ``jdn`` düzeyindeki işlevlerle alınır.

Bu modüldeki ``*_to_miladi`` işlevleri tek bir modelin sonucunu döndürür ve
geçersiz girdide ``GecersizTarih`` fırlatır. Model kimliği, adaylar ve
uyarılar için ``cevir_sonuc`` / ``metinden_sonuc`` kullanın.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from . import adlar, hicri, mali, rumi
from ._jdn import gregorian_to_jdn, jdn_to_julian
from .hatalar import GecersizTarih
from .sonuc import (aralik_hesapla, cevir_sonuc, jdn_to_date, metinden_sonuc, miladi_sonuc,
                    sapma_dogrula)

GUN_ADLARI = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")


@dataclass(frozen=True)
class Tarih:
    takvim: str
    yil: int
    ay: int
    gun: int

    @property
    def ay_adi(self) -> str:  # Rumî ve Malî aynı ay adlarını kullanır
        tablo = hicri.AY_ADLARI if self.takvim == "hicri" else rumi.AY_ADLARI
        return tablo[self.ay - 1]

    def __str__(self) -> str:
        return f"{self.gun} {self.ay_adi} {self.yil}"


def _jdn_to_date(jdn: int) -> date:
    return jdn_to_date(jdn)


def _date_to_jdn(tarih: date) -> int:
    return gregorian_to_jdn(tarih.year, tarih.month, tarih.day)


def hicri_to_miladi(yil: int, ay: int | str, gun: int) -> date:
    """Aritmetik Hicrî tarihi Miladî'ye çevirir (gerçek tarih ±1-2 gün sapabilir)."""
    return _jdn_to_date(hicri.hicri_to_jdn(yil, adlar.hicri_ay(ay), gun))


def miladi_to_hicri(tarih: date) -> Tarih:
    return Tarih("hicri", *hicri.jdn_to_hicri(_date_to_jdn(tarih)))


def rumi_to_miladi(yil: int, ay: int | str, gun: int) -> date:
    """Rumî (Malî) tarihi Miladî'ye çevirir. Ay numarası Miladî sıradadır (3 = Mart)."""
    return _jdn_to_date(rumi.rumi_to_jdn(yil, adlar.rumi_ay(ay), gun))


def miladi_to_rumi(tarih: date) -> Tarih:
    return Tarih("rumi", *rumi.jdn_to_rumi(_date_to_jdn(tarih)))


def mali_to_miladi(yil: int, ay: int | str, gun: int, sivis=None, profil=None) -> date:
    """Malî tarihi (1677-1925) tek bir modele göre Miladî'ye çevirir.

    1256 ve sonrası Rumî ile aynıdır. 1840 öncesi sonuç **modeldir**: varsayılan
    ``mali-akgur-kural`` profili (``mali.PROFILLER``); ``profil=`` ile başka bir
    profil ya da ``sivis=`` ile özel bir sıvış listesi seçilir. Modeller
    arasındaki farkı görmek için ``cevir_sonuc("mali", ...)`` kullanın.
    """
    return _jdn_to_date(mali.mali_to_jdn(yil, adlar.rumi_ay(ay), gun, sivis, profil))


def miladi_to_mali(tarih: date, sivis=None, profil=None) -> Tarih:
    return Tarih("mali", *mali.jdn_to_mali(_date_to_jdn(tarih), sivis, profil))


def miladi_to_mali_adaylari(tarih: date) -> dict[str, Tarih]:
    """Bir Miladî günün bütün aday Malî modellerindeki karşılığı (model kimliği -> tarih)."""
    return {p.kimlik: Tarih("mali", *t) for p, t in mali.ters_adaylar(_date_to_jdn(tarih))}


def rumi_to_julyen(yil: int, ay: int | str, gun: int) -> tuple[int, int, int]:
    return jdn_to_julian(rumi.rumi_to_jdn(yil, adlar.rumi_ay(ay), gun))


def hicri_to_rumi(yil: int, ay: int | str, gun: int) -> Tarih:
    return miladi_to_rumi(hicri_to_miladi(yil, ay, gun))


def rumi_to_hicri(yil: int, ay: int | str, gun: int) -> Tarih:
    return miladi_to_hicri(rumi_to_miladi(yil, ay, gun))


def gun_adi(tarih: date) -> str:
    return GUN_ADLARI[tarih.weekday()]


def olasi_aralik(yil: int, ay: int | str, gun: int, sapma: int = 2) -> tuple[date, date]:
    """Hicrî tarihin gözlem farkı nedeniyle düşebileceği Miladî aralık.

    ±``sapma`` gün bir çalışma toleransıdır; istatistiksel güven aralığı ya da
    tarihî gözlem için garanti değildir.
    """
    sapma = sapma_dogrula(sapma)   # en çok SAPMA_UST_SINIRI (30) gün
    jdn = hicri.hicri_to_jdn(yil, adlar.hicri_ay(ay), gun)
    jdn_to_date(jdn)
    return aralik_hesapla(jdn, sapma)[0]   # 1-9999 sınırında kırpılır


def hafta_gunuyle_esle(yil: int, ay: int | str, gun: int, belge_gunu: str,
                       sapma: int = 2) -> list[date]:
    """Belgede yazan haftanın gününe (ör. "Cuma") uyan Miladî adayları döndürür.

    Osmanlı belgeleri çoğu zaman günü de yazar; aritmetik sonuç ±``sapma`` gün
    içinde bu güne uyan tarihlere daraltılır. En yakın aday listenin başındadır.
    """
    sapma = sapma_dogrula(sapma)
    hedef = _gun_no(belge_gunu)
    orta = hicri_to_miladi(yil, ay, gun)
    bas, son = olasi_aralik(yil, ay, gun, sapma)
    adaylar = [bas + timedelta(days=k) for k in range((son - bas).days + 1)]
    uyan = [t for t in adaylar if t.weekday() == hedef]
    return sorted(uyan, key=lambda t: abs((t - orta).days))


def _gun_no(ad: str) -> int:
    anahtar = adlar._anahtar(ad)
    for i, g in enumerate(GUN_ADLARI):
        if adlar._anahtar(g) == anahtar:
            return i
    ekler = {"yevmulcuma": 4, "cuma": 4, "sali": 1, "carsamba": 2,
             "persembe": 3, "cumartesi": 5, "pazar": 6, "ahad": 6}
    if anahtar in ekler:
        return ekler[anahtar]
    raise ValueError(f"Gün adı tanınmadı: {ad!r}")


def metinden_cevir(metin: str, takvim: str) -> date:
    """"12 Rebîülevvel 1300" ya da "15 Şubat 1332" gibi metni Miladî'ye çevirir."""
    gun, ay, yil = adlar.coz(metin)
    if takvim == "hicri":
        return hicri_to_miladi(yil, ay, gun)
    if takvim == "rumi":
        return rumi_to_miladi(yil, ay, gun)
    if takvim == "mali":
        return mali_to_miladi(yil, ay, gun)
    raise ValueError("takvim 'hicri', 'rumi' ya da 'mali' olmalı")


def donustur(kaynak: str, yil: int, ay: int | str, gun: int, hedef: str, profil=None):
    """Bir takvimden ötekine doğrudan çeviri (Miladî üzerinden, JDN ile).

    ``kaynak``: hicri | rumi | mali | miladi (miladi için ``ay`` sayı olmalı).
    ``hedef``: hicri | rumi | mali | miladi. Miladî hedefte ``date``, diğerlerinde
    ``Tarih`` döner. Malî tarafta ``profil`` seçilen modeli belirler; sonuç o
    modelin sonucudur, belirsizlik bilgisi için ``cevir_sonuc`` kullanın.
    """
    if kaynak == "miladi":
        t = date(yil, ay, gun)
    elif kaynak == "mali":
        t = mali_to_miladi(yil, ay, gun, profil=profil)
    elif kaynak in ("hicri", "rumi"):
        t = (hicri_to_miladi if kaynak == "hicri" else rumi_to_miladi)(yil, ay, gun)
    else:
        raise ValueError("kaynak takvim hicri, rumi, mali ya da miladi olmalı")
    if hedef == "miladi":
        return t
    if hedef == "hicri":
        return miladi_to_hicri(t)
    if hedef == "rumi":
        return miladi_to_rumi(t)
    if hedef == "mali":
        return miladi_to_mali(t, profil=profil)
    raise ValueError("hedef takvim hicri, rumi, mali ya da miladi olmalı")


__all__ = ["GUN_ADLARI", "GecersizTarih", "Tarih", "cevir_sonuc", "donustur", "gun_adi",
           "hafta_gunuyle_esle", "hicri_to_miladi", "hicri_to_rumi", "mali_to_miladi",
           "metinden_cevir", "metinden_sonuc", "miladi_sonuc", "miladi_to_hicri", "miladi_to_mali",
           "miladi_to_mali_adaylari", "miladi_to_rumi", "olasi_aralik", "rumi_to_hicri",
           "rumi_to_julyen", "rumi_to_miladi"]
