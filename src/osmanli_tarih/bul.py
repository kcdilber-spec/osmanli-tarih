"""Belge metninde geçen Hicrî, Rumî ve Malî tarih ifadelerini bulup çevirir.

Tanınan biçimler:
- "12 Rebîülevvel 1300", "fî 12 Rebîülevvel sene 1300" (Hicrî ay adları)
- "15 Şubat 1332", "1 Teşrîn-i Evvel 1320" (Rumî ay adları)
- "29/Za/1306", "29 Za 1306" (Devlet Arşivleri katalog kısaltmaları, Hicrî)

Sınırlar (bilerek):
- Takvim yalnız **ay adından** çıkarılır; belgenin başlığı ya da bağlamı
  okunmaz. Jülyen ay adı ve 1256 öncesi yıl Malî sayılır; bu varsayım bulguya
  uyarı olarak yazılır ve sonuç ``belirsiz`` olur.
- Yıl 3 ya da 4 basamaklı olmalıdır. Hicrî ay adlarında 100-1500, Jülyen ay
  adlarında en çok 1341 aranır. Jülyen ay adıyla 1342 ve sonrası yıllar
  Miladî sayılıp atlanır; 1088 öncesi yıllar geçersiz bulgu olarak döner.
- Gün 1-3 basamaklıdır; 0 ya da ayın uzunluğunu aşan günler (ör. 40, 100)
  atlanmaz, geçersiz (ya da Hicrî 30. gün için profil dışı) bulgu olarak döner.
- Katalog kısaltmaları "/" ya da "." ile ayrıldığında büyük-küçük harf
  duyarsızdır (29/za/1306); boşlukla ayrıldığında yalnız katalogdaki yazım
  (29 Za 1306) tanınır.
- Ay adından sonra en çok iki sözcük daha okunur; "sene" dışındakiler uyarıyla
  ``belirsiz`` olur. Daha uzun bozuk ifadeler bulunmaz.

Her bulgu ``sonuc`` alanında tek tip ``Sonuc`` taşır (durum, model, adaylar,
uyarılar).
"""
from __future__ import annotations

import dataclasses
import re
from dataclasses import dataclass
from datetime import date

from . import adlar
from .hatalar import GecersizTarih
from .sonuc import Aday, Sonuc, cevir_sonuc

_HARF = r"[A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîûÊêÔô'’\-]"
_AY = rf"{_HARF}+(?:[ \-]{_HARF}+){{0,2}}"
_GUN = r"(?P<gun>\d{1,3})"
_YIL = r"(?P<yil>\d{3,4})"
_SENE = r"(?:\s+(?:sene(?:si)?|sn\.?))?"

_ADLI = re.compile(
    rf"(?<![\w/])(?:f[îi]\s+)?{_GUN}\s+(?P<ay>{_AY}){_SENE}\s+{_YIL}(?!\d)", re.IGNORECASE)
_KISA = re.compile(
    rf"(?<![\w/]){_GUN}\s*[/.\s]\s*(?P<ay>Ra|Ca|Za|M|S|R|C|B|Ş|N|L|Z)\.?\s*[/.\s]\s*{_YIL}(?!\d)")
# Büyük-küçük harf duyarsız biçim yalnız "/" ya da "." ayırıcıyla aranır; boşlukla
# ayrılmış küçük harfli tek harfler ("12 s 1300") düz metinde yanlış bulguya yol açar.
_KISA_I = re.compile(
    rf"(?<![\w/]){_GUN}\s*[/.]\s*(?P<ay>ra|ca|za|m|s|r|c|b|ş|n|l|z)\.?\s*[/.]\s*{_YIL}(?!\d)",
    re.IGNORECASE)

_SENE_SOZCUKLERI = {"sene", "senesi", "sn"}
_MODERN_AYLAR = {"ocak", "ekim", "kasim", "aralik"}
HICRI_YIL_ARALIGI = (100, 1500)
JULYEN_ADLI_SON_YIL = 1341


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
    sonuc: Sonuc | None = None

    @property
    def durum(self) -> str | None:
        return self.sonuc.durum if self.sonuc else None

    @property
    def model(self) -> str | None:
        return self.sonuc.model if self.sonuc else None

    @property
    def uyarilar(self) -> tuple[str, ...]:
        return self.sonuc.uyarilar if self.sonuc else ()

    @property
    def adaylar(self) -> tuple[Aday, ...]:
        return self.sonuc.adaylar if self.sonuc else ()


def _takvim_bul(ay: str) -> tuple[str, int] | None:
    for takvim, fonk in (("hicri", adlar.hicri_ay), ("rumi", adlar.rumi_ay)):
        try:
            return takvim, fonk(ay)
        except GecersizTarih:
            continue
    return None


def tarihleri_bul(metin: str, profil=None) -> list[Bulgu]:
    """Metindeki tarih ifadelerini bulur. ``profil``: Malî tarihler için model."""
    bulgular: list[Bulgu] = []
    dolu: list[tuple[int, int]] = []

    for desen in (_KISA, _KISA_I):
        for m in desen.finditer(metin):
            yil = int(m["yil"])
            if not HICRI_YIL_ARALIGI[0] <= yil <= HICRI_YIL_ARALIGI[1]:
                continue
            if any(b < m.end() and m.start() < s for b, s in dolu):
                continue
            kisa = m["ay"][0].upper() + m["ay"][1:].lower()
            bulgular.append(_bulgu(m, "hicri", int(m["gun"]), adlar.KISALTMALAR[kisa], yil, []))
            dolu.append(m.span())

    for m in _ADLI.finditer(metin):
        if any(b <= m.start() < s for b, s in dolu):
            continue
        ay_metni, ek_uyari = m["ay"], []
        bulunan, sozcukler = None, ay_metni.split()
        # En uzun ay adından başla: "Teşrîn-i Evvel sene", "Rebiülevvel yanlış fazla"
        for k in range(len(sozcukler), 0, -1):
            bulunan = _takvim_bul(" ".join(sozcukler[:k]))
            if bulunan is not None:
                kalan = sozcukler[k:]
                if any(adlar._anahtar(s) not in _SENE_SOZCUKLERI for s in kalan):
                    ek_uyari.append("Ay adından sonra tanınmayan sözcük yok sayıldı: "
                                    f"{' '.join(kalan)!r}; okuma belgeyle denetlenmeli")
                ay_metni = " ".join(sozcukler[:k])
                break
        if bulunan is None:
            continue
        takvim, ay = bulunan
        yil = int(m["yil"])
        if takvim == "hicri" and not HICRI_YIL_ARALIGI[0] <= yil <= HICRI_YIL_ARALIGI[1]:
            continue
        if takvim == "rumi":
            if yil > JULYEN_ADLI_SON_YIL:
                continue   # büyük olasılıkla Miladî yıl
            if adlar._anahtar(ay_metni) in _MODERN_AYLAR:
                ek_uyari.append(f"Modern ay adı ({ay_metni}); belgede Rumî/Malî takvim "
                                "kullanıldığı varsayıldı")
            if yil < 1256:
                takvim = "mali"
                ek_uyari.append("Jülyen ay adı ve 1256 öncesi yıl: Malî takvim varsayıldı; "
                                "belgenin takvimi bağlamdan doğrulanmalı")
        bulgular.append(_bulgu(m, takvim, int(m["gun"]), ay, yil, ek_uyari, profil))

    return sorted(bulgular, key=lambda b: b.baslangic)


def _bulgu(m: re.Match, takvim: str, gun: int, ay: int, yil: int, ek_uyari: list[str],
           profil=None) -> Bulgu:
    kw = {"profil": profil} if takvim == "mali" else {}
    s = cevir_sonuc(takvim, yil, ay, gun, girdi=m.group(0), **kw)
    if ek_uyari:
        # Bulma aşamasındaki varsayımlar, çevrilmiş bir sonucu belirsiz yapar
        durum = "belirsiz" if s.miladi is not None else s.durum
        s = dataclasses.replace(s, durum=durum, uyarilar=(*ek_uyari, *s.uyarilar))
    return Bulgu(m.group(0), m.start(), m.end(), takvim, gun, ay, yil, s.miladi, s.hata, s)
