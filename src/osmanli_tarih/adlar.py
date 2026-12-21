"""Ay adlarını yazım farklarına dayanıklı biçimde tanır.

"Rebiülevvel", "Rebi'ül-evvel", "rebiulevvel" ya da "Teşrin-i Evvel",
"Tesrinievvel" gibi yazımların hepsi aynı aya eşlenir.
"""
from __future__ import annotations

import unicodedata

from . import hicri, rumi
from .hatalar import GecersizTarih


def _anahtar(metin: str) -> str:
    metin = metin.replace("İ", "i").replace("I", "ı").lower()
    metin = metin.replace("ı", "i")
    ayrik = unicodedata.normalize("NFKD", metin)
    return "".join(c for c in ayrik if c.isalnum() and not unicodedata.combining(c))


_HICRI_EK = {
    "rebiulevvel": 3, "rebievvel": 3, "rebiulahir": 4, "rebiulahar": 4, "rebiussani": 4,
    "rebiahir": 4, "cemaziyelula": 5, "cemaziyelahire": 6, "cemaziyulahir": 6,
    "cemaziyulevvel": 5, "recep": 7, "saban": 8, "sevval": 10, "zilkade": 11,
    "zilkaide": 11, "zilkide": 11, "zilhicce": 12, "sefer": 2,
}
_RUMI_EK = {
    "ocak": 1, "kanunusani": 1, "kanunisani": 1, "subat": 2, "agustos": 8, "agostos": 8,
    "ekim": 10, "tesrinievvel": 10, "tesrinevvel": 10, "kasim": 11, "tesrinisani": 11,
    "tesrinsani": 11, "aralik": 12, "kanunuevvel": 12, "kanunievvel": 12,
}

_HICRI = {**{_anahtar(a): i + 1 for i, a in enumerate(hicri.AY_ADLARI)}, **_HICRI_EK}
_RUMI = {**{_anahtar(a): i + 1 for i, a in enumerate(rumi.AY_ADLARI)}, **_RUMI_EK}


# Devlet Arşivleri (BOA) kataloglarındaki Hicrî ay kısaltmaları. Büyük-küçük
# harf ve noktalı yazımlar önemlidir: S = Safer, Ş = Şâban; R = Rebîülâhir,
# Ra = Rebîülevvel; C = Cemâziyelâhir, Ca = Cemâziyelevvel.
KISALTMALAR = {
    "M": 1, "S": 2, "Ra": 3, "R": 4, "Ca": 5, "C": 6,
    "B": 7, "Ş": 8, "N": 9, "L": 10, "Za": 11, "Z": 12,
}


def hicri_ay(ad: str | int) -> int:
    if isinstance(ad, str) and ad.strip().rstrip(".") in KISALTMALAR:
        return KISALTMALAR[ad.strip().rstrip(".")]
    return _bul(ad, _HICRI, "Hicrî")


def rumi_ay(ad: str | int) -> int:
    return _bul(ad, _RUMI, "Rumî")


def _bul(ad: str | int, tablo: dict[str, int], takvim: str) -> int:
    if isinstance(ad, int) and not isinstance(ad, bool):
        return ad
    if not isinstance(ad, str):
        raise GecersizTarih(f"{takvim} ay adı ya da numarası olmalı: {ad!r}")
    if ad.strip().isdigit():
        return int(ad)
    no = tablo.get(_anahtar(ad))
    if no is None:
        raise GecersizTarih(f"{takvim} ay adı tanınmadı: {ad!r}")
    return no


def coz(metin: str) -> tuple[int, str, int]:
    """"15 Şubat 1332" ya da "29/Za/1306" biçimindeki metni (gün, ay, yıl) olarak böler."""
    metin = metin.strip()
    if "/" in metin:
        parcalar = [p.strip() for p in metin.split("/")]
        if len(parcalar) == 3 and parcalar[0].isdigit() and parcalar[2].isdigit():
            return int(parcalar[0]), parcalar[1], int(parcalar[2])
    parcalar = metin.split()
    if parcalar and _anahtar(parcalar[0]) == "fi":
        parcalar = parcalar[1:]
    parcalar = [p for p in parcalar if _anahtar(p) not in ("sene", "senesi", "sn")]
    if len(parcalar) < 3 or not parcalar[0].isdigit() or not parcalar[-1].isdigit():
        raise GecersizTarih(f"Tarih 'gün ay yıl' biçiminde olmalı: {metin!r}")
    return int(parcalar[0]), " ".join(parcalar[1:-1]), int(parcalar[-1])
