"""Hicrî (kamerî) takvim: aritmetik (tablo) yöntemi.

Osmanlı belgelerindeki Hicrî tarihler ayın gözlemine dayanır. Aritmetik
takvim bu gözlemi bilemez; sonuç gerçek tarihten 1-2 gün sapabilir. Bu
yüzden ``olasi_aralik`` ve ``hafta_gunuyle_esle`` yardımcıları verilir.

Yöntem (model kimliği ``hicri-tablo-II-sivil``): 30 yıllık döngüde 2, 5, 7,
10, 13, 16, 18, 21, 24, 26, 29. yıllar artık yıldır (355 gün); başlangıç
(1 Muharrem 1) Jülyen 16 Temmuz 622 Cuma'dır. Van Gent'in sınıflandırmasında bu
"Tip II, sivil (Cuma) başlangıç" tablo takvimidir. Tip I ya da Perşembe
başlangıçlı varyantlar başka sonuç verir; tablo takvimi gözleme dayalı tarihî
ay başlarının yerine geçmez.
"""
from __future__ import annotations

from ._jdn import gregorian_to_jdn
from .hatalar import GecersizTarih

HICRI_EPOCH_JDN = 1948440  # 1 Muharrem 1 = Jülyen 16 Temmuz 622 (Cuma)
MODEL = "hicri-tablo-II-sivil"
SON_YIL = 9666             # Python ``date`` üst sınırına (9999) sığan son Hicrî yıl

AY_ADLARI = (
    "Muharrem", "Safer", "Rebîülevvel", "Rebîülâhir", "Cemâziyelevvel",
    "Cemâziyelâhir", "Receb", "Şâban", "Ramazan", "Şevvâl", "Zilkade", "Zilhicce",
)


def artik_yil_mi(yil: int) -> bool:
    return (14 + 11 * yil) % 30 < 11


def ay_uzunlugu(yil: int, ay: int) -> int:
    if ay == 12 and artik_yil_mi(yil):
        return 30
    return 30 if ay % 2 == 1 else 29


def tamsayi(deger, ad: str) -> int:
    """bool ve kesirli değerleri reddeder; ``GecersizTarih`` fırlatır."""
    if isinstance(deger, bool) or not isinstance(deger, int):
        raise GecersizTarih(f"{ad} tamsayı olmalı: {deger!r}")
    return deger


def dogrula(yil: int, ay: int, gun: int) -> None:
    yil, ay, gun = tamsayi(yil, "Yıl"), tamsayi(ay, "Ay"), tamsayi(gun, "Gün")
    if not 1 <= yil <= SON_YIL:
        raise GecersizTarih(f"Hicrî yıl 1-{SON_YIL} arasında olmalı: {yil}")
    if not 1 <= ay <= 12:
        raise GecersizTarih(f"Hicrî ay 1-12 arasında olmalı: {ay}")
    son = ay_uzunlugu(yil, ay)
    if not 1 <= gun <= son:
        raise GecersizTarih(f"{AY_ADLARI[ay - 1]} {yil} ayı {son} gün çeker: {gun}")


def hicri_to_jdn(yil: int, ay: int, gun: int) -> int:
    dogrula(yil, ay, gun)
    return (HICRI_EPOCH_JDN - 1 + (yil - 1) * 354 + (3 + 11 * yil) // 30
            + 29 * (ay - 1) + ay // 2 + gun)


def jdn_to_hicri(jdn: int) -> tuple[int, int, int]:
    if jdn < HICRI_EPOCH_JDN:
        raise GecersizTarih("Tarih Hicrî takvimin başlangıcından önce")
    yil = (30 * (jdn - HICRI_EPOCH_JDN) + 10646) // 10631
    ay_basi = hicri_to_jdn(yil, 1, 1)
    ay = min(12, (jdn - ay_basi) * 2 // 59 + 1)
    while ay > 1 and hicri_to_jdn(yil, ay, 1) > jdn:
        ay -= 1
    while ay < 12 and hicri_to_jdn(yil, ay + 1, 1) <= jdn:
        ay += 1
    gun = jdn - hicri_to_jdn(yil, ay, 1) + 1
    return yil, ay, gun


__all__ = ["AY_ADLARI", "MODEL", "dogrula", "tamsayi", "artik_yil_mi", "ay_uzunlugu", "hicri_to_jdn", "jdn_to_hicri",
           "gregorian_to_jdn"]
