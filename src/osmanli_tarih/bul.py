"""Belge metninde geçen Hicrî ve Rumî tarih ifadelerini bulup çevirir.

Tanınan biçimler:
- "12 Rebîülevvel 1300", "fî 12 Rebîülevvel sene 1300" (Hicrî ay adları)
- "15 Şubat 1332", "1 Teşrîn-i Evvel 1320" (Rumî ay adları; 1256 öncesi yıllar Malî sayılır)
- "29/Za/1306", "29 Za 1306" (Devlet Arşivleri katalog kısaltmaları, Hicrî)

Bulunan her ifade için takvim, çözümlenen tarih ve Miladî karşılık döner.
Geçersiz tarihler (ör. 30 Safer) atlanmaz; ``hata`` alanında nedeniyle döner.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from . import adlar, cevir
from .hatalar import GecersizTarih

_HARF = r"[A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîûÊêÔô'’\-]"
_AY = rf"{_HARF}+(?:[ \-]{_HARF}+)?"
_GUN = r"(?P<gun>[0-3]?\d)"
_YIL = r"(?P<yil>1[0-3]\d\d)"
_SENE = r"(?:\s+(?:sene(?:si)?|sn\.?))?"

_ADLI = re.compile(
    rf"(?<![\w/])(?:f[îi]\s+)?{_GUN}\s+(?P<ay>{_AY}){_SENE}\s+{_YIL}(?!\d)", re.IGNORECASE)
_KISA = re.compile(
    rf"(?<![\w/]){_GUN}\s*[/.\s]\s*(?P<ay>Ra|Ca|Za|M|S|R|C|B|Ş|N|L|Z)\.?\s*[/.\s]\s*{_YIL}(?!\d)")


@dataclass(frozen=True)
class Bulgu:
    metin: str
    baslangic: int
    bitis: int
    takvim: str | None
    gun: int
    ay: int | None
    yil: int
    miladi: date | None
    hata: str | None = None


def _takvim_bul(ay: str) -> tuple[str, int] | None:
    for takvim, fonk in (("hicri", adlar.hicri_ay), ("rumi", adlar.rumi_ay)):
        try:
            return takvim, fonk(ay)
        except GecersizTarih:
            continue
    return None


def _cevir(takvim: str, yil: int, ay: int, gun: int) -> date:
    if takvim == "hicri":
        return cevir.hicri_to_miladi(yil, ay, gun)
    if takvim == "mali":
        return cevir.mali_to_miladi(yil, ay, gun)
    return cevir.rumi_to_miladi(yil, ay, gun)


def tarihleri_bul(metin: str) -> list[Bulgu]:
    bulgular: list[Bulgu] = []
    dolu: list[tuple[int, int]] = []

    for m in _KISA.finditer(metin):
        gun, yil, ay = int(m["gun"]), int(m["yil"]), adlar.KISALTMALAR[m["ay"]]
        bulgular.append(_bulgu(m, "hicri", gun, ay, yil))
        dolu.append(m.span())

    for m in _ADLI.finditer(metin):
        if any(b <= m.start() < s for b, s in dolu):
            continue
        ay_metni = m["ay"]
        # "12 Mart sene 1300" gibi durumlarda ayın ardından gelen sözcüğü ayıkla
        bulunan = _takvim_bul(ay_metni)
        if bulunan is None and " " in ay_metni:
            bulunan = _takvim_bul(ay_metni.split()[0])
        if bulunan is None:
            continue
        takvim, ay = bulunan
        if takvim == "rumi" and int(m["yil"]) < 1256:
            takvim = "mali"   # 1840 öncesi Julyen ay adlı tarihler Malî takvimdir
        bulgular.append(_bulgu(m, takvim, int(m["gun"]), ay, int(m["yil"])))

    return sorted(bulgular, key=lambda b: b.baslangic)


def _bulgu(m: re.Match, takvim: str, gun: int, ay: int, yil: int) -> Bulgu:
    try:
        miladi, hata = _cevir(takvim, yil, ay, gun), None
    except GecersizTarih as h:
        miladi, hata = None, str(h)
    return Bulgu(m.group(0), m.start(), m.end(), takvim, gun, ay, yil, miladi, hata)
