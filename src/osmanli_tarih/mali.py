"""Malî takvim, 1677-1925.

1256 (1840) ve sonrası için Malî takvim Rumî takvimle aynıdır; bu yıllar
``rumi`` modülüne bırakılır. Bu modül 1088-1255 Malî yıllarını ekler.

Kurallar ve kaynakları:
- Yılbaşı Jülyen 1 Mart'tır; aylar ve günler Jülyen takvimidir
  (A. Necati Akgür, "Takvim", TDV İslâm Ansiklopedisi).
- Başlangıç: 4 Safer 1088 (8 Nisan 1677) tarihli ferman (Akgür). Paket ilk
  Malî yıl olarak 1 Mart 1088 = Jülyen 1 Mart 1677'yi kabul eder.
- Yıl numarası: yılbaşının (1 Mart) içinde bulunduğu Hicrî yılın numarası
  (Akgür). Hicrî yıl Jülyen yıldan ~11 gün kısa olduğundan yaklaşık 33 yılda
  bir Hicrî yıl numarası hiç yılbaşına denk gelmez ve atlanır: sıvış yılı.
- 1872'de kural bozuldu: 1 Mart 1288 = 3 Muharrem 1289 (Akgür). O tarihten
  sonra yıl numarası Jülyen yıl - 584 olarak sabit kaldı; bu da Rumî takvimdir.

Belirsizlik: Bu kurala göre atlanan yıllar 1121, 1154, 1188, 1221 ve 1255'tir;
1255 Akgür'le örtüşür. Halil Sahillioğlu ("Sıvış Yılı Buhranları") listesinde
ise 1121, 1155, 1189, 1222, 1256 yer alır. İki liste yalnızca 1742, 1775 ve 1807
yılbaşlarında ayrışır. Fark, aritmetik Hicrî takvimin ±1-2 günlük sapmasından,
atlamanın fermanla bir yıl sonra uygulanmasından ya da etiketleme farkından
kaynaklanabilir; belgelerle doğrulanmamıştır. Bu nedenle sıvış listesi
``sivis`` parametresiyle değiştirilebilir ve atlamaya yakın yıllar ``uyari``
ile işaretlenir.
"""
from __future__ import annotations

from functools import lru_cache

from . import rumi
from ._jdn import jdn_to_julian, julian_month_length, julian_to_jdn
from .hatalar import GecersizTarih
from .hicri import jdn_to_hicri

AY_ADLARI = rumi.AY_ADLARI
ILK_YIL = 1088
ILK_JULYEN_YIL = 1677
RUMI_BASLANGIC = 1256          # 1 Mart 1256 = Jülyen 1 Mart 1840
SON_JULYEN_YIL = 1839          # Malî 1255 öncesinin son yılbaşı yılı


@lru_cache(maxsize=None)
def kurala_gore_sivis() -> tuple[int, ...]:
    """Akgür'ün kuralından hesaplanan sıvış yılları (1677-1840)."""
    atlanan, onceki = [], None
    for jyil in range(ILK_JULYEN_YIL, SON_JULYEN_YIL + 2):
        yil = jdn_to_hicri(julian_to_jdn(jyil, 3, 1))[0]
        if onceki is not None:
            atlanan.extend(range(onceki + 1, yil))
        onceki = yil
    return tuple(atlanan)


# Sahillioğlu'nun listesi (1256/1840 dahil). 1840 öncesindeki dört yıl
# sivis=SAHILLIOGLU_SIVIS[:-1] ile kullanılabilir; 1256 yerine 1255 atlanır,
# çünkü 1 Mart 1256 = 13 Mart 1840 kesindir. İki liste yalnızca 1742, 1775 ve
# 1807 yılbaşlarında ayrışır: o yıla kuralla bir numara, Sahillioğlu'yla bir
# önceki numara düşer.
SAHILLIOGLU_SIVIS = (1121, 1155, 1189, 1222, 1256)


@lru_cache(maxsize=None)
def _tablo(sivis: tuple[int, ...]) -> tuple[dict[int, int], dict[int, int]]:
    """Malî yıl -> yılbaşının Jülyen yılı ve tersi."""
    yildan, julyenden = {}, {}
    yil = ILK_YIL
    for jyil in range(ILK_JULYEN_YIL, SON_JULYEN_YIL + 1):
        while yil in sivis:
            yil += 1
        yildan[yil], julyenden[jyil] = jyil, yil
        yil += 1
    if julyenden[SON_JULYEN_YIL] != RUMI_BASLANGIC - 2:
        raise ValueError(
            "Sıvış listesi 1840'taki 1 Mart 1256 başlangıcıyla tutarsız: "
            f"1839 yılbaşı {julyenden[SON_JULYEN_YIL]} çıkıyor, 1254 olmalı")
    return yildan, julyenden


def _sivis(sivis) -> tuple[int, ...]:
    return kurala_gore_sivis() if sivis is None else tuple(sorted(sivis))


def mali_to_jdn(yil: int, ay: int, gun: int, sivis=None) -> int:
    if yil >= RUMI_BASLANGIC:
        return rumi.rumi_to_jdn(yil, ay, gun)
    liste = _sivis(sivis)
    if yil < ILK_YIL:
        raise GecersizTarih(f"Malî takvim {ILK_YIL} (1677) yılında başlar: {yil}")
    if yil in liste:
        raise GecersizTarih(f"{yil} bir sıvış yılıdır; Malî takvimde bu yıl numarası kullanılmadı")
    yildan, _ = _tablo(liste)
    if yil not in yildan:
        raise GecersizTarih(f"{yil} Malî yılı bu sıvış listesiyle desteklenen aralıkta değil")
    if not 1 <= ay <= 12:
        raise GecersizTarih(f"Ay 1-12 arasında olmalı (1 = Kânûn-ı Sânî): {ay}")
    jyil = yildan[yil] if ay >= 3 else yildan[yil] + 1
    son = julian_month_length(jyil, ay)
    if not 1 <= gun <= son:
        raise GecersizTarih(f"{AY_ADLARI[ay - 1]} {yil} için gün 1-{son} arasında olmalı: {gun}")
    return julian_to_jdn(jyil, ay, gun)


def jdn_to_mali(jdn: int, sivis=None) -> tuple[int, int, int]:
    if jdn >= julian_to_jdn(1840, 3, 1):
        return rumi.jdn_to_rumi(jdn)
    if jdn < julian_to_jdn(ILK_JULYEN_YIL, 3, 1):
        raise GecersizTarih("Malî takvim Jülyen 1 Mart 1677'de başlar")
    jyil, ay, gun = jdn_to_julian(jdn)
    bas = jyil if ay >= 3 else jyil - 1
    _, julyenden = _tablo(_sivis(sivis))
    return julyenden[bas], ay, gun


def uyari(yil: int, sivis=None) -> str | None:
    """Yıl bir sıvışa komşuysa ya da kaynaklar ayrışıyorsa açıklama döndürür."""
    if yil >= RUMI_BASLANGIC:
        return None
    liste = _sivis(sivis)
    farkli = set(liste) ^ set(s for s in SAHILLIOGLU_SIVIS if s < RUMI_BASLANGIC)
    yakin = [s for s in set(liste) | farkli if abs(yil - s) <= 1]
    if yakin:
        return (f"{yil} yılı bir sıvış yılına komşu ({', '.join(map(str, sorted(yakin)))}); "
                "kaynaklar sıvış yılı konusunda ayrışıyor, belgedeki Hicrî tarihle karşılaştırın")
    return None
