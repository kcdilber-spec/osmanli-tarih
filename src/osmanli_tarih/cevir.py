"""Kullanıcıya yönelik çeviri işlevleri.

Miladî tarihler ``datetime.date`` olarak döner (1582 öncesi için öncül
Gregoryen takvim). Jülyen karşılık gerekirse ``jdn`` düzeyindeki işlevler
kullanılabilir.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from . import adlar, hicri, mali, rumi
from ._jdn import gregorian_to_jdn, jdn_to_gregorian, jdn_to_julian

GUN_ADLARI = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")


@dataclass(frozen=True)
class Tarih:
    takvim: str
    yil: int
    ay: int
    gun: int

    @property
    def ay_adi(self) -> str:
        tablo = hicri.AY_ADLARI if self.takvim == "hicri" else rumi.AY_ADLARI
        return tablo[self.ay - 1]

    def __str__(self) -> str:
        return f"{self.gun} {self.ay_adi} {self.yil}"


def _jdn_to_date(jdn: int) -> date:
    return date(*jdn_to_gregorian(jdn))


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


def mali_to_miladi(yil: int, ay: int | str, gun: int, sivis=None) -> date:
    """Malî tarihi (1677-1925) Miladî'ye çevirir. 1256 ve sonrası Rumî ile aynıdır.

    ``sivis`` verilirse varsayılan sıvış yılı listesinin yerine kullanılır.
    """
    return _jdn_to_date(mali.mali_to_jdn(yil, adlar.rumi_ay(ay), gun, sivis))


def miladi_to_mali(tarih: date, sivis=None) -> Tarih:
    return Tarih("mali", *mali.jdn_to_mali(_date_to_jdn(tarih), sivis))


def rumi_to_julyen(yil: int, ay: int | str, gun: int) -> tuple[int, int, int]:
    return jdn_to_julian(rumi.rumi_to_jdn(yil, adlar.rumi_ay(ay), gun))


def hicri_to_rumi(yil: int, ay: int | str, gun: int) -> Tarih:
    return miladi_to_rumi(hicri_to_miladi(yil, ay, gun))


def rumi_to_hicri(yil: int, ay: int | str, gun: int) -> Tarih:
    return miladi_to_hicri(rumi_to_miladi(yil, ay, gun))


def gun_adi(tarih: date) -> str:
    return GUN_ADLARI[tarih.weekday()]


def olasi_aralik(yil: int, ay: int | str, gun: int, sapma: int = 2) -> tuple[date, date]:
    """Hicrî tarihin gözlem farkı nedeniyle düşebileceği Miladî aralık."""
    orta = hicri_to_miladi(yil, ay, gun)
    return orta - timedelta(days=sapma), orta + timedelta(days=sapma)


def hafta_gunuyle_esle(yil: int, ay: int | str, gun: int, belge_gunu: str,
                       sapma: int = 2) -> list[date]:
    """Belgede yazan haftanın gününe (ör. "Cuma") uyan Miladî adayları döndürür.

    Osmanlı belgeleri çoğu zaman günü de yazar; aritmetik sonuç ±``sapma`` gün
    içinde bu güne uyan tarihlere daraltılır. En yakın aday listenin başındadır.
    """
    hedef = _gun_no(belge_gunu)
    orta = hicri_to_miladi(yil, ay, gun)
    adaylar = [orta + timedelta(days=k) for k in range(-sapma, sapma + 1)]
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
