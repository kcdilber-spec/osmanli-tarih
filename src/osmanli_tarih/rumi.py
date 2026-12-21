"""Rumî (Malî) takvim, 1840-1925.

Kurallar:
- 1 Mart 1256 (13 Mart 1840 Miladî) ile başlar; aylar ve günler Jülyen takvimidir.
- Yıl Mart'ta başlar. Mart-Aralık ayları Jülyen (Rumî yıl + 584) yılına,
  Ocak-Şubat ayları (Kânûn-ı Sânî, Şubat) Jülyen (Rumî yıl + 585) yılına düşer.
- 1917 düzeltmesi: 15 Şubat 1332'yi (28 Şubat 1917) 1 Mart 1333 (1 Mart 1917)
  izler; 16-28 Şubat 1332 (13 gün) hiç yaşanmamıştır. Jülyen 1917 artık yıl
  olmadığından 29 Şubat 1332 zaten yoktur. 1333 yılı Mart-Aralık on aydır ve
  günler artık Miladî takvime eşittir.
- 1334 yılı 1 Ocak 1918'de başlar; 1334-1341 yılları Miladî yılın aynısıdır
  (Rumî yıl + 584). Takvim 1 Ocak 1926'da yerini Miladî takvime bırakır.
"""
from __future__ import annotations

from ._jdn import (gregorian_month_length, gregorian_to_jdn, jdn_to_gregorian,
                   jdn_to_julian, julian_month_length, julian_to_jdn)
from .hatalar import GecersizTarih
from .hicri import tamsayi

MODEL = "rumi-resmi-1840-1925"

# Ay numaraları Miladî sırayla verilir: 1 = Kânûn-ı Sânî (Ocak), 3 = Mart.
AY_ADLARI = (
    "Kânûn-ı Sânî", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
    "Ağustos", "Eylül", "Teşrîn-i Evvel", "Teşrîn-i Sânî", "Kânûn-ı Evvel",
)

ILK_YIL, SON_YIL = 1256, 1341
_ILK_JDN = julian_to_jdn(1840, 3, 1)            # 1 Mart 1256
_REFORM_JDN = gregorian_to_jdn(1917, 3, 1)      # 1 Mart 1333
_OCAK_1918_JDN = gregorian_to_jdn(1918, 1, 1)   # 1 Kânûn-ı Sânî 1334
_SON_JDN = gregorian_to_jdn(1925, 12, 31)       # 31 Kânûn-ı Evvel 1341


def rumi_to_jdn(yil: int, ay: int, gun: int) -> int:
    yil, ay, gun = tamsayi(yil, "Yıl"), tamsayi(ay, "Ay"), tamsayi(gun, "Gün")
    if not ILK_YIL <= yil <= SON_YIL:
        raise GecersizTarih(f"Rumî yıl {ILK_YIL}-{SON_YIL} arasında olmalı: {yil}")
    if not 1 <= ay <= 12:
        raise GecersizTarih(f"Ay 1-12 arasında olmalı (1 = Kânûn-ı Sânî): {ay}")
    ad = AY_ADLARI[ay - 1]
    if yil <= 1332:
        jyil = yil + 584 if ay >= 3 else yil + 585
        son = julian_month_length(jyil, ay)
        if yil == 1332 and ay == 2:
            son = 15
        if not 1 <= gun <= son:
            ek = " (1917 düzeltmesinde 16-28 Şubat 1332 atlandı)" if yil == 1332 and ay == 2 else ""
            raise GecersizTarih(f"{ad} {yil} için gün 1-{son} arasında olmalı: {gun}{ek}")
        return julian_to_jdn(jyil, ay, gun)
    if yil == 1333 and ay < 3:
        raise GecersizTarih("1333 yılı yalnız Mart-Kânûn-ı Evvel aylarından oluşur")
    gyil = yil + 584
    son = gregorian_month_length(gyil, ay)
    if not 1 <= gun <= son:
        raise GecersizTarih(f"{ad} {yil} için gün 1-{son} arasında olmalı: {gun}")
    return gregorian_to_jdn(gyil, ay, gun)


def jdn_to_rumi(jdn: int) -> tuple[int, int, int]:
    if not _ILK_JDN <= jdn <= _SON_JDN:
        raise GecersizTarih("Rumî takvim yalnız 13 Mart 1840 - 31 Aralık 1925 arasında kullanıldı")
    if jdn < _REFORM_JDN:
        jyil, ay, gun = jdn_to_julian(jdn)
        return (jyil - 584 if ay >= 3 else jyil - 585), ay, gun
    gyil, ay, gun = jdn_to_gregorian(jdn)
    if jdn < _OCAK_1918_JDN:
        return 1333, ay, gun
    return gyil - 584, ay, gun
